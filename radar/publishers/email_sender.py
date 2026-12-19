"""Envio local da edição HTML do Novo Nexo via SMTP (stdlib Python, 100% sem APIs pagas)."""

from __future__ import annotations

import os
import re
import smtplib
import ssl
from dataclasses import dataclass
from datetime import datetime
from email.message import EmailMessage
from email.utils import formataddr
from pathlib import Path
from typing import Optional
from zoneinfo import ZoneInfo


DEFAULT_EMAIL_FROM = "contato@cadubarbosa.com.br"
DEFAULT_EMAIL_FROM_NAME = "Novo Nexo"
DEFAULT_EMAIL_TO = "sicwnb@gmail.com"


class EmailConfigError(ValueError):
    """Erro lançado quando faltam parâmetros obrigatórios de SMTP no .env."""


@dataclass
class SMTPConfig:
    host: str
    port: int
    security: str  # "starttls" | "ssl" | "none"
    user: str
    password: str
    email_from: str
    email_from_name: str
    email_to: str
    timeout_seconds: int = 30

    @classmethod
    def from_env(
        cls,
        from_override: Optional[str] = None,
        to_override: Optional[str] = None,
    ) -> "SMTPConfig":
        host = os.getenv("SMTP_HOST", "").strip()
        port_raw = os.getenv("SMTP_PORT", "587").strip() or "587"
        try:
            port = int(port_raw)
        except ValueError as exc:
            raise EmailConfigError(f"SMTP_PORT inválido: {port_raw!r}") from exc

        default_security = "ssl" if port == 465 else "starttls"
        security = (os.getenv("SMTP_SECURITY", default_security).strip() or default_security).lower()
        if security not in {"starttls", "ssl", "none"}:
            raise EmailConfigError(
                f"SMTP_SECURITY inválido: {security!r}. Use 'starttls', 'ssl' ou 'none'."
            )

        email_from = (from_override or os.getenv("EMAIL_FROM") or DEFAULT_EMAIL_FROM).strip()
        email_from_name = (os.getenv("EMAIL_FROM_NAME") or DEFAULT_EMAIL_FROM_NAME).strip()
        email_to = (to_override or os.getenv("EMAIL_TO") or DEFAULT_EMAIL_TO).strip()
        user = (os.getenv("SMTP_USER") or email_from).strip()
        password = os.getenv("SMTP_PASSWORD", "").strip()

        missing: list[str] = []
        if not host:
            missing.append("SMTP_HOST")
        if not password:
            missing.append("SMTP_PASSWORD")
        if not email_from:
            missing.append("EMAIL_FROM")
        if not email_to:
            missing.append("EMAIL_TO")

        if missing:
            raise EmailConfigError(
                "Configuração SMTP incompleta no arquivo .env. Variáveis ausentes: "
                + ", ".join(missing)
            )

        return cls(
            host=host,
            port=port,
            security=security,
            user=user,
            password=password,
            email_from=email_from,
            email_from_name=email_from_name,
            email_to=email_to,
        )


def find_latest_edition_html(output_dir: Path, file_prefix: str = "NOVO_NEXO") -> Optional[Path]:
    """Localiza o arquivo HTML mais recente da edição real na pasta output/."""
    if not output_dir.exists():
        return None
    candidates = [
        p
        for p in output_dir.glob(f"{file_prefix}_*.html")
        if p.is_file() and not p.stem.endswith("_DEMO")
    ]
    if not candidates:
        return None
    candidates.sort(key=lambda p: (p.name, p.stat().st_mtime), reverse=True)
    return candidates[0]


def _extract_date_label(html_path: Path, timezone_name: str = "America/Sao_Paulo") -> str:
    match = re.search(r"(\d{4})-(\d{2})-(\d{2})", html_path.stem)
    if match:
        year, month, day = match.groups()
        return f"{day}/{month}/{year}"
    try:
        tz = ZoneInfo(timezone_name)
    except Exception:
        tz = ZoneInfo("UTC")
    return datetime.now(tz).strftime("%d/%m/%Y")


def build_edition_email(
    html_path: Path,
    email_from: str,
    email_to: str,
    email_from_name: str = DEFAULT_EMAIL_FROM_NAME,
    timezone_name: str = "America/Sao_Paulo",
) -> EmailMessage:
    """Monta a mensagem de e-mail curta com a edição HTML completa em anexo."""
    if not html_path.exists() or not html_path.is_file():
        raise FileNotFoundError(f"Arquivo HTML da edição não encontrado: {html_path}")

    date_label = _extract_date_label(html_path, timezone_name=timezone_name)
    msg = EmailMessage()
    msg["From"] = formataddr((email_from_name, email_from))
    msg["To"] = email_to
    msg["Subject"] = f"NOVO NEXO | Edição de {date_label}"

    body_text = (
        "Bom dia,\n\n"
        f"Segue em anexo a edição de {date_label} do Novo Nexo, pronta para leitura "
        "offline no celular ou no computador.\n\n"
        "Basta abrir o arquivo HTML em anexo no navegador.\n"
    )
    msg.set_content(body_text, charset="utf-8")

    html_bytes = html_path.read_bytes()
    msg.add_attachment(
        html_bytes,
        maintype="text",
        subtype="html",
        filename=html_path.name,
        params={"charset": "utf-8"},
    )
    return msg


def send_edition_email(
    html_path: Path,
    smtp_config: SMTPConfig,
    timezone_name: str = "America/Sao_Paulo",
    dry_run: bool = False,
) -> EmailMessage:
    """Envia a edição HTML via SMTP (STARTTLS, SSL ou plain) ou apenas valida em dry_run."""
    msg = build_edition_email(
        html_path=html_path,
        email_from=smtp_config.email_from,
        email_to=smtp_config.email_to,
        email_from_name=smtp_config.email_from_name,
        timezone_name=timezone_name,
    )
    if dry_run:
        return msg

    context = ssl.create_default_context()
    if smtp_config.security == "ssl":
        with smtplib.SMTP_SSL(
            smtp_config.host,
            smtp_config.port,
            timeout=smtp_config.timeout_seconds,
            context=context,
        ) as server:
            server.login(smtp_config.user, smtp_config.password)
            server.send_message(msg)
    else:
        with smtplib.SMTP(
            smtp_config.host,
            smtp_config.port,
            timeout=smtp_config.timeout_seconds,
        ) as server:
            server.ehlo()
            if smtp_config.security == "starttls":
                server.starttls(context=context)
                server.ehlo()
            server.login(smtp_config.user, smtp_config.password)
            server.send_message(msg)

    return msg
