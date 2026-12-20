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
from radar.url_utils import canonicalize_url, extract_domain, is_safe_public_url


TAG_RE = re.compile(r"<[^>]+>")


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


def _make_article_id(url: str, external_id: Optional[str]) -> str:
    seed = f"{url}|{external_id or ''}"
    return hashlib.sha256(seed.encode("utf-8")).hexdigest()[:16]


def _extract_entry_image(entry: object) -> Optional[str]:
    """Extrai a primeira URL de imagem válida (media_content, thumbnail, enclosure ou <img>)."""
    candidates: list[str] = []
    if hasattr(entry, "get"):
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
                img = soup.find("img", src=True)
                if img and img.get("src"):
                    candidates.append(str(img["src"]))

    for url in candidates:
        cleaned = url.strip()
        if not cleaned or cleaned.lower().startswith("data:"):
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

    def _collect_single_feed(
        self, client: httpx.Client, source: SourceConfig
    ) -> tuple[list[Article], SourceAuditEntry]:
        last_error: Optional[str] = None
        raw_content: Optional[bytes] = None

        for attempt in range(self.max_retries + 1):
            try:
                response = client.get(source.url)
                response.raise_for_status()
                if len(response.content) > self.max_response_bytes:
                    raise ValueError(
                        f"Resposta excede limite de {self.max_response_bytes} bytes"
                    )
                raw_content = response.content
                break
            except Exception as exc:
                last_error = str(exc)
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

        collected: list[Article] = []
        default_category = source.categories[0] if source.categories else "other"

        for entry in entries[: self.max_items_per_feed]:
            link = (entry.get("link") or "").strip()
            title = _clean_html_snippet(entry.get("title"))
            if not link or not title:
                continue

            safe_link, _ = is_safe_public_url(link)
            if not safe_link:
                continue

            canonical = canonicalize_url(link)
            published_at = _parse_entry_datetime(entry, "published_parsed", "published")
            updated_at = _parse_entry_datetime(entry, "updated_parsed", "updated")

            summary = _clean_html_snippet(
                entry.get("summary") or entry.get("description")
            )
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
                    updated_at=updated_at,
                    language=source.language,
                    summary_original=summary,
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
