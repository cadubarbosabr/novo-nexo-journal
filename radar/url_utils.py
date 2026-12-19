"""Utilitários de URL, normalização e proteção contra SSRF."""

from __future__ import annotations

import ipaddress
import socket
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse


TRACKING_PARAM_PREFIXES = (
    "utm_",
    "fbclid",
    "gclid",
    "mc_cid",
    "mc_eid",
    "ref",
    "ref_src",
    "ref_url",
    "s",
    "source",
    "campaign",
    "igshid",
    "ocid",
    "ncid",
    "cmpid",
    "wt.mc_id",
)

BLOCKED_HOSTNAMES = {
    "localhost",
    "localhost.localdomain",
    "ip6-localhost",
    "ip6-loopback",
    "metadata.google.internal",
    "metadata",
    "169.254.169.254",
}


def canonicalize_url(url: str) -> str:
    """Remove parâmetros de rastreamento, fragmentos e padroniza esquema/host."""
    parsed = urlparse(url.strip())
    scheme = parsed.scheme.lower()
    netloc = parsed.netloc.lower()
    if netloc.endswith(":80") and scheme == "http":
        netloc = netloc[:-3]
    elif netloc.endswith(":443") and scheme == "https":
        netloc = netloc[:-4]

    path = parsed.path or "/"
    if path != "/" and path.endswith("/"):
        path = path.rstrip("/")

    filtered_query = []
    for key, value in parse_qsl(parsed.query, keep_blank_values=False):
        lowered = key.lower()
        if any(lowered == p or lowered.startswith(p) for p in TRACKING_PARAM_PREFIXES):
            continue
        filtered_query.append((key, value))
    filtered_query.sort()
    query = urlencode(filtered_query)

    return urlunparse((scheme, netloc, path, "", query, ""))


def extract_domain(url: str) -> str:
    parsed = urlparse(url.strip())
    host = (parsed.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    return host


def is_safe_public_url(url: str, resolve_dns: bool = False) -> tuple[bool, str]:
    """Valida se a URL usa HTTP/HTTPS e não aponta para redes privadas/loopback/metadados."""
    try:
        parsed = urlparse(url.strip())
    except Exception:
        return False, "URL malformada"

    if parsed.scheme not in ("http", "https"):
        return False, f"Protocolo não permitido: {parsed.scheme}"

    host = (parsed.hostname or "").strip().lower()
    if not host:
        return False, "Host ausente"

    if host in BLOCKED_HOSTNAMES or host.endswith(".local") or host.endswith(".internal"):
        return False, f"Host bloqueado por política SSRF: {host}"

    try:
        ip = ipaddress.ip_address(host)
        if _is_private_or_reserved_ip(ip):
            return False, f"Endereço IP privado ou reservado bloqueado: {host}"
        return True, "OK"
    except ValueError:
        pass

    if resolve_dns:
        try:
            infos = socket.getaddrinfo(host, None)
            for info in infos:
                addr = info[4][0]
                ip = ipaddress.ip_address(addr)
                if _is_private_or_reserved_ip(ip):
                    return False, f"DNS resolve para IP privado/reservado: {addr}"
        except socket.gaierror:
            return False, f"Falha ao resolver DNS para {host}"
        except Exception as exc:
            return False, f"Erro ao validar host {host}: {exc}"

    return True, "OK"


def _is_private_or_reserved_ip(ip: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    return (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    )
