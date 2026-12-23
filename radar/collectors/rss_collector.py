"""Coletor de feeds RSS/Atom com timeout, tratamento de falhas e normalização UTC."""

from __future__ import annotations

import hashlib
import logging
import re
import time
from calendar import timegm
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html import unescape
from typing import Any, Optional

import feedparser
import httpx
from bs4 import BeautifulSoup

from radar.models import Article, SourceAuditEntry, SourceConfig
from radar.text_cleanup import clean_blocks, join_blocks
from radar.url_utils import canonicalize_url, extract_domain, is_safe_public_url


TAG_RE = re.compile(r"<[^>]+>")
DATE_ONLY_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# Tamanhos guardados por matéria: o resumo inteiro e o começo do texto completo do feed.
MAX_SUMMARY_CHARS = 4000
MAX_CONTENT_CHARS = 1800


def _clean_html_snippet(raw: Optional[str]) -> Optional[str]:
    if not raw:
        return None
    text = TAG_RE.sub(" ", unescape(raw))
    text = re.sub(r"\s+", " ", text).strip()
    return text or None


def _parse_entry_datetime(entry: Any, parsed_key: str, raw_key: str) -> Optional[datetime]:
    struct_time = entry.get(parsed_key)
    if struct_time:
        try:
            timestamp = timegm(struct_time)
            return datetime.fromtimestamp(timestamp, tz=timezone.utc)
        except Exception:
            pass

    raw_val = entry.get(raw_key)
    if isinstance(raw_val, str) and raw_val.strip():
        try:
            dt = parsedate_to_datetime(raw_val.strip())
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.astimezone(timezone.utc)
        except Exception:
            try:
                dt = datetime.fromisoformat(raw_val.strip().replace("Z", "+00:00"))
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt.astimezone(timezone.utc)
            except Exception:
                return None
    return None


def _parse_published(entry: Any, is_rss: bool) -> tuple[Optional[datetime], Optional[datetime], bool]:
    """Devolve (publicação, atualização, só_o_dia) sem inventar data ausente."""
    published = _parse_entry_datetime(entry, "published_parsed", "published")
    updated = _parse_entry_datetime(entry, "updated_parsed", "updated")
    raw = str(entry.get("published") or "").strip()
    if published is None and updated is not None and is_rss:
        # RSS 1.0 (Nature) informa a publicação em dc:date, que o feedparser chama de "updated".
        published, updated = updated, None
        raw = str(entry.get("updated") or "").strip()
    if published is not None and DATE_ONLY_RE.match(raw):
        # Meio-dia UTC cai no mesmo dia no Brasil; à meia-noite a página mostraria a véspera.
        return published.replace(hour=12), updated, True
    return published, updated, False


def _make_article_id(url: str, external_id: Optional[str]) -> str:
    seed = f"{url}|{external_id or ''}"
    return hashlib.sha256(seed.encode("utf-8")).hexdigest()[:16]


# Logotipo em SVG e pixel de contagem não são a foto da matéria. O nome "logo" sozinho não
# basta: a foto de uma matéria sobre o Google pode se chamar "logo-google.jpg".
_NOT_A_PHOTO_RE = re.compile(r"\.svg(?:$|\?)|/(?:ebc|pixel|spacer|blank|1x1|loading\w*)\.(?:gif|png)(?:$|\?)", re.IGNORECASE)


def _extract_entry_image(entry: object) -> Optional[str]:
    """Extrai a primeira URL de imagem válida (media_content, thumbnail, enclosure ou <img>)."""
    candidates: list[str] = []
    if hasattr(entry, "get"):
        if isinstance(entry.get("imagem-destaque"), str):  # Agência Brasil
            candidates.append(entry["imagem-destaque"])
        for item in entry.get("media_content") or []:
            if isinstance(item, dict) and item.get("url"):
                media_type = str(item.get("type") or "").lower()
                if not media_type or media_type.startswith("image/"):
                    candidates.append(str(item["url"]))
        for item in entry.get("media_thumbnail") or []:
            if isinstance(item, dict) and item.get("url"):
                candidates.append(str(item["url"]))
        for enc in entry.get("enclosures") or []:
            if isinstance(enc, dict) and enc.get("href"):
                enc_type = str(enc.get("type") or "").lower()
                if enc_type.startswith("image/"):
                    candidates.append(str(enc["href"]))
        html_blobs = [str(entry.get("summary") or ""), str(entry.get("description") or "")]
        for content_item in entry.get("content") or []:
            if isinstance(content_item, dict) and content_item.get("value"):
                html_blobs.append(str(content_item["value"]))
        for raw_html in html_blobs:
            if "<img" in raw_html.lower():
                soup = BeautifulSoup(raw_html, "html.parser")
                candidates.extend(str(img["src"]) for img in soup.find_all("img", src=True))

    for url in candidates:
        cleaned = url.strip()
        if not cleaned or cleaned.lower().startswith("data:") or _NOT_A_PHOTO_RE.search(cleaned):
            continue
        safe, _ = is_safe_public_url(cleaned, resolve_dns=False)
        if safe:
            return cleaned
    return None


class RSSCollector:
    """Coleta entradas de múltiplos feeds RSS/Atom sem interromper em falhas isoladas."""

    def __init__(
        self,
        timeout_seconds: float = 15.0,
        max_retries: int = 2,
        backoff_seconds: float = 1.5,
        max_items_per_feed: int = 25,
        max_response_bytes: int = 2_097_152,
        user_agent: str = "RadarUtilBot/1.0 (+local-editorial-curator)",
        logger: Optional[logging.Logger] = None,
    ) -> None:
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self.backoff_seconds = backoff_seconds
        self.max_items_per_feed = max_items_per_feed
        self.max_response_bytes = max_response_bytes
        self.user_agent = user_agent
        self.logger = logger or logging.getLogger("radar_util.rss")

    def collect(
        self, sources: list[SourceConfig]
    ) -> tuple[list[Article], list[SourceAuditEntry]]:
        articles: list[Article] = []
        audits: list[SourceAuditEntry] = []

        headers = {
            "User-Agent": self.user_agent,
            "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml;q=0.9, */*;q=0.1",
        }

        with httpx.Client(
            timeout=self.timeout_seconds,
            follow_redirects=True,
            max_redirects=5,
            headers=headers,
        ) as client:
            for source in sources:
                safe, reason = is_safe_public_url(source.url)
                if not safe:
                    self.logger.warning("Feed bloqueado (%s): %s", source.name, reason)
                    audits.append(
                        SourceAuditEntry(
                            source_name=source.name,
                            source_type="rss",
                            url_or_query=source.url,
                            status="BLOCKED",
                            items_collected=0,
                            error_message=reason,
                        )
                    )
                    continue

                feed_articles, audit = self._collect_single_feed(client, source)
                articles.extend(feed_articles)
                audits.append(audit)

        return articles, audits

    @staticmethod
    def _is_final_refusal(exc: Exception) -> bool:
        """403, 404 e afins não mudam em segundos: insistir só atrasa a edição."""
        if isinstance(exc, httpx.ProxyError):
            return True
        if not isinstance(exc, httpx.HTTPStatusError):
            return False
        status = exc.response.status_code
        return 400 <= status < 500 and status not in (408, 425, 429)

    def _download(self, client: httpx.Client, url: str) -> bytes:
        response = client.get(url)
        response.raise_for_status()
        if len(response.content) > self.max_response_bytes:
            raise ValueError(f"Resposta excede limite de {self.max_response_bytes} bytes")
        return response.content

    def _extra_pages(self, client: httpx.Client, source: SourceConfig) -> list[Any]:
        """Páginas seguintes do feed. São um complemento: falha aqui não derruba a fonte."""
        entries: list[Any] = []
        for page in range(2, source.pages + 1):
            separator = "&" if "?" in source.url else "?"
            try:
                content = self._download(client, f"{source.url}{separator}paged={page}")
            except Exception as exc:
                self.logger.info("Feed '%s': página %d indisponível (%s)", source.name, page, exc)
                break
            entries.extend(feedparser.parse(content).entries or [])
        return entries

    def _collect_single_feed(
        self, client: httpx.Client, source: SourceConfig
    ) -> tuple[list[Article], SourceAuditEntry]:
        last_error: Optional[str] = None
        raw_content: Optional[bytes] = None

        for attempt in range(self.max_retries + 1):
            try:
                raw_content = self._download(client, source.url)
                break
            except Exception as exc:
                last_error = str(exc)
                if self._is_final_refusal(exc):
                    break
                if attempt < self.max_retries:
                    time.sleep(self.backoff_seconds * (attempt + 1))

        if raw_content is None:
            self.logger.warning("Falha ao coletar RSS '%s': %s", source.name, last_error)
            return [], SourceAuditEntry(
                source_name=source.name,
                source_type="rss",
                url_or_query=source.url,
                status="ERROR",
                items_collected=0,
                error_message=last_error,
            )

        parsed = feedparser.parse(raw_content)
        entries = list(parsed.entries or [])
        if not entries and parsed.bozo:
            err = f"Feed malformado: {parsed.bozo_exception}"
            self.logger.warning("Feed '%s' malformado: %s", source.name, err)
            return [], SourceAuditEntry(
                source_name=source.name,
                source_type="rss",
                url_or_query=source.url,
                status="ERROR",
                items_collected=0,
                error_message=err,
            )

        is_rss = str(parsed.version or "").startswith("rss")
        limit = self.max_items_per_feed * source.pages
        if source.pages > 1:
            entries.extend(self._extra_pages(client, source))

        collected: list[Article] = []
        seen_urls: set[str] = set()
        default_category = source.categories[0] if source.categories else "other"

        for entry in entries[:limit]:
            link = (entry.get("link") or "").strip()
            title = _clean_html_snippet(entry.get("title"))
            if not link or not title:
                continue

            safe_link, _ = is_safe_public_url(link)
            if not safe_link:
                continue

            canonical = canonicalize_url(link)
            if canonical in seen_urls:
                continue
            seen_urls.add(canonical)
            published_at, updated_at, date_only = _parse_published(entry, is_rss)

            summary = join_blocks(
                clean_blocks(entry.get("summary") or entry.get("description"), title),
                MAX_SUMMARY_CHARS,
            )
            full_html = max((str(c.get("value") or "") for c in entry.get("content") or []), key=len, default="")
            content = join_blocks(clean_blocks(full_html, title), MAX_CONTENT_CHARS, "\n\n")
            if content == summary:
                content = None
            author = _clean_html_snippet(entry.get("author"))
            image_url = _extract_entry_image(entry)
            external_id = (entry.get("id") or entry.get("guid") or "").strip() or None

            try:
                article = Article(
                    id=_make_article_id(canonical, external_id),
                    title=title,
                    url=canonical,
                    source_name=source.name,
                    source_domain=extract_domain(canonical),
                    author=author,
                    published_at=published_at,
                    published_date_only=date_only,
                    updated_at=updated_at,
                    language=source.language,
                    summary_original=summary,
                    content_text=content,
                    tags=[str(t.get("term")) for t in entry.get("tags") or [] if t.get("term")],
                    image_url=image_url,
                    category=default_category,
                    source_quality=source.reliability,
                    origin_collector="rss",
                    external_id=external_id,
                )
                collected.append(article)
            except Exception as exc:
                self.logger.debug("Item ignorado em '%s': %s", source.name, exc)

        self.logger.info("RSS '%s': %d itens coletados", source.name, len(collected))
        return collected, SourceAuditEntry(
            source_name=source.name,
            source_type="rss",
            url_or_query=source.url,
            status="OK",
            items_collected=len(collected),
        )
