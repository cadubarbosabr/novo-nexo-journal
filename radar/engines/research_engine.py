"""Motor de pesquisa: consolida RSS, pesquisa web Tavily e atribui categorias."""

from __future__ import annotations

import logging
import math
import re
from datetime import datetime
from typing import Optional

from radar.collectors.article_extractor import ArticleExtractor
from radar.collectors.rss_collector import RSSCollector
from radar.collectors.web_search_collector import TavilyWebSearchCollector
from radar.config import AppConfig
from radar.models import Article, CategoryConfig, SourceAuditEntry


class ResearchEngine:
    """Coordena a coleta em fontes RSS e pesquisa web opcional."""

    def __init__(
        self,
        config: AppConfig,
        logger: Optional[logging.Logger] = None,
    ) -> None:
        self.config = config
        self.logger = logger or logging.getLogger("radar_util.research")

    def collect_all(
        self,
        period_start: datetime,
        period_end: datetime,
        category_slugs: Optional[list[str]] = None,
    ) -> tuple[list[Article], list[SourceAuditEntry]]:
        net = self.config.settings.get("network", {})
        col = self.config.settings.get("collection", {})
        app = self.config.settings.get("app", {})

        categories = self.config.enabled_categories(category_slugs)
        sources = self.config.enabled_sources(category_slugs)

        rss_collector = RSSCollector(
            timeout_seconds=float(net.get("request_timeout_seconds", 15)),
            max_retries=int(net.get("max_retries", 2)),
            backoff_seconds=float(net.get("backoff_seconds", 1.5)),
            max_items_per_feed=int(col.get("max_items_per_feed", 25)),
            max_response_bytes=int(net.get("max_response_bytes", 2_097_152)),
            user_agent=str(app.get("user_agent", "RadarUtilBot/1.0")),
            logger=self.logger,
        )
        rss_articles, rss_audits = rss_collector.collect(sources)

        web_articles: list[Article] = []
        web_audits: list[SourceAuditEntry] = []
        if not self.config.local_only and self.config.has_tavily:
            period_days = max(
                1, math.ceil((period_end - period_start).total_seconds() / 86400.0)
            )
            tavily_collector = TavilyWebSearchCollector(
                api_key=self.config.tavily_api_key,
                timeout_seconds=float(net.get("request_timeout_seconds", 15)),
                max_retries=int(net.get("max_retries", 2)),
                backoff_seconds=float(net.get("backoff_seconds", 1.5)),
                max_results_per_query=int(col.get("tavily_max_results_per_query", 5)),
                search_depth=str(col.get("tavily_search_depth", "basic")),
                logger=self.logger,
            )
            web_articles, web_audits = tavily_collector.collect(
                categories=categories,
                period_days=period_days,
            )
        else:
            self.logger.info(
                "Modo 100%% local ativo: coleta executada diretamente via feeds RSS/Atom sem APIs externas."
            )

        combined = rss_articles + web_articles
        audits = rss_audits + web_audits

        self._assign_categories(combined, categories, sources)

        if category_slugs:
            allowed = {c.slug for c in categories}
            combined = [a for a in combined if a.category in allowed]

        if net.get("extract_article_content", True) and combined:
            extractor = ArticleExtractor(
                timeout_seconds=float(net.get("request_timeout_seconds", 12)),
                max_response_bytes=int(net.get("max_response_bytes", 2_097_152)),
                respect_robots_txt=bool(net.get("respect_robots_txt", True)),
                user_agent=str(app.get("user_agent", "RadarUtilBot/1.0")),
                logger=self.logger,
            )
            extractor.enrich(combined, max_to_fetch=25)

        return combined, audits

    @staticmethod
    def _assign_categories(
        articles: list[Article],
        categories: list[CategoryConfig],
        sources: Optional[list] = None,
    ) -> None:
        """Refina a categoria respeitando fontes especializadas (ex.: esportes ou catolicismo)."""
        valid_slugs = {c.slug for c in categories}
        source_cats_by_name: dict[str, list[str]] = {}
        if sources:
            for src in sources:
                source_cats_by_name[src.name] = list(src.categories)

        # Pré-compila padrões com limite de palavra para evitar falsos positivos
        # por substring (ex.: "ces" em "devices" ou "expo" em "exposures").
        cat_patterns = {
            cat.slug: [
                re.compile(rf"(?<!\w){re.escape(kw.strip().lower())}(?!\w)")
                for kw in cat.keywords
                if kw and kw.strip()
            ]
            for cat in categories
        }

        for article in articles:
            allowed_for_source = source_cats_by_name.get(article.source_name, [])
            # Se a fonte é dedicada a uma única editoria (ex.: ge Esportes, Vatican News),
            # preserva a editoria da fonte para evitar desvios absurdos (ex.: futebol em Ciência).
            if len(allowed_for_source) == 1 and allowed_for_source[0] in valid_slugs:
                article.category = allowed_for_source[0]
                continue

            haystack = " ".join(
                filter(
                    None,
                    [article.title, article.summary_original or ""],
                )
            ).lower()

            candidate_cats = [
                c
                for c in categories
                if not allowed_for_source or c.slug in allowed_for_source
            ] or categories

            best_slug = article.category if article.category in valid_slugs else "other"
            best_hits = 0
            for cat in candidate_cats:
                hits = sum(1 for pat in cat_patterns.get(cat.slug, ()) if pat.search(haystack))
                if hits > best_hits:
                    best_hits = hits
                    best_slug = cat.slug

            if best_hits >= 1 or article.category not in valid_slugs:
                article.category = best_slug
