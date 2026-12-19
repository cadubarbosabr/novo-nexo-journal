"""Adaptador para pesquisa web complementar via Tavily Search API."""

from __future__ import annotations

import hashlib
import logging
import time
from datetime import datetime, timezone
from typing import Optional

import httpx

from radar.models import Article, CategoryConfig, SourceAuditEntry, SourceQuality
from radar.url_utils import canonicalize_url, extract_domain, is_safe_public_url


TAVILY_SEARCH_URL = "https://api.tavily.com/search"


def _parse_iso_date(raw: Optional[str]) -> Optional[datetime]:
    if not raw or not isinstance(raw, str):
        return None
    cleaned = raw.strip()
    if not cleaned:
        return None
    try:
        dt = datetime.fromisoformat(cleaned.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except Exception:
        return None


class TavilyWebSearchCollector:
    """Executa consultas por categoria na Tavily Search API quando configurada."""

    def __init__(
        self,
        api_key: Optional[str],
        timeout_seconds: float = 20.0,
        max_retries: int = 2,
        backoff_seconds: float = 1.5,
        max_results_per_query: int = 5,
        search_depth: str = "basic",
        logger: Optional[logging.Logger] = None,
    ) -> None:
        self.api_key = api_key
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self.backoff_seconds = backoff_seconds
        self.max_results_per_query = max_results_per_query
        self.search_depth = search_depth
        self.logger = logger or logging.getLogger("radar_util.tavily")

    def collect(
        self,
        categories: list[CategoryConfig],
        period_days: int = 1,
    ) -> tuple[list[Article], list[SourceAuditEntry]]:
        if not self.api_key:
            self.logger.info(
                "TAVILY_API_KEY ausente: pesquisa web ignorada; seguindo com RSS."
            )
            return [], []

        articles: list[Article] = []
        audits: list[SourceAuditEntry] = []

        with httpx.Client(timeout=self.timeout_seconds) as client:
            for category in categories:
                for query in category.search_queries:
                    found, audit = self._run_query(client, category, query, period_days)
                    articles.extend(found)
                    audits.append(audit)

        return articles, audits

    def _run_query(
        self,
        client: httpx.Client,
        category: CategoryConfig,
        query: str,
        period_days: int,
    ) -> tuple[list[Article], SourceAuditEntry]:
        payload = {
            "api_key": self.api_key,
            "query": query,
            "search_depth": self.search_depth,
            "max_results": self.max_results_per_query,
            "days": max(1, period_days),
            "include_answer": False,
            "include_raw_content": False,
        }

        data = None
        last_error: Optional[str] = None
        for attempt in range(self.max_retries + 1):
            try:
                response = client.post(TAVILY_SEARCH_URL, json=payload)
                response.raise_for_status()
                data = response.json()
                break
            except Exception as exc:
                last_error = str(exc)
                if attempt < self.max_retries:
                    time.sleep(self.backoff_seconds * (attempt + 1))

        if data is None:
            self.logger.warning(
                "Falha na consulta Tavily (%s): %s", category.slug, last_error
            )
            return [], SourceAuditEntry(
                source_name=f"Tavily ({category.name})",
                source_type="web_search",
                url_or_query=query,
                status="ERROR",
                items_collected=0,
                error_message=last_error,
            )

        collected: list[Article] = []
        for item in data.get("results", []):
            raw_url = (item.get("url") or "").strip()
            title = (item.get("title") or "").strip()
            if not raw_url or not title:
                continue

            safe, _ = is_safe_public_url(raw_url)
            if not safe:
                continue

            canonical = canonicalize_url(raw_url)
            domain = extract_domain(canonical)
            article_id = hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]
            published_at = _parse_iso_date(item.get("published_date"))
            snippet = (item.get("content") or "").strip() or None

            try:
                article = Article(
                    id=article_id,
                    title=title,
                    url=canonical,
                    source_name=domain,
                    source_domain=domain,
                    published_at=published_at,
                    language="pt-BR" if any(c in query for c in "áéíóúãõç") else "en",
                    summary_original=snippet,
                    category=category.slug,
                    source_quality=SourceQuality.LEVEL_C,
                    origin_query=query,
                    origin_collector="tavily",
                )
                collected.append(article)
            except Exception as exc:
                self.logger.debug("Resultado Tavily ignorado: %s", exc)

        self.logger.info(
            "Tavily [%s] '%s': %d resultados", category.slug, query, len(collected)
        )
        return collected, SourceAuditEntry(
            source_name=f"Tavily ({category.name})",
            source_type="web_search",
            url_or_query=query,
            status="OK",
            items_collected=len(collected),
        )
