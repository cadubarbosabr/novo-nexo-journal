"""Motor editorial: monta matérias publicadas, audita fontes e consolida a edição."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Optional

from radar.config import AppConfig
from radar.engines.intelligence_engine import IntelligenceEngine
from radar.translator import PortugueseTranslator, is_portuguese
from radar.url_utils import is_safe_public_url
from radar.models import (
    Article,
    ConfidenceLevel,
    Edition,
    EditionType,
    PublishedStory,
    SourceAuditEntry,
    SourceQuality,
    StorySource,
)


class EditorialEngine:
    """Converte artigos aprovados em PublishedStory auditadas e monta a Edition."""

    def __init__(
        self,
        config: AppConfig,
        intelligence_engine: IntelligenceEngine,
        logger: Optional[logging.Logger] = None,
    ) -> None:
        self.config = config
        self.intelligence = intelligence_engine
        self.logger = logger or logging.getLogger("radar_util.editorial")
        self.translator = PortugueseTranslator(logger=self.logger)

    def assemble_edition(
        self,
        edition_id: str,
        approved_articles: list[Article],
        group_map: dict[str, list[Article]],
        source_audit: list[SourceAuditEntry],
        period_start: datetime,
        period_end: datetime,
        edition_type: EditionType = EditionType.REAL,
    ) -> Edition:
        cat_map = self.config.category_map()
        curation_cfg = self.config.settings.get("curation", {})
        max_per_cat = int(curation_cfg.get("max_stories_per_category", 8))
        max_headlines = int(curation_cfg.get("max_headlines", 5))
        openai_cfg = self.config.settings.get("openai", {})
        max_ai_stories = int(openai_cfg.get("max_stories_for_synthesis", 25))

        per_cat_counter: dict[str, int] = {}
        stories: list[PublishedStory] = []
        ai_calls = 0

        for article in approved_articles:
            cat_slug = article.category if article.category in cat_map else "other"
            if per_cat_counter.get(cat_slug, 0) >= max_per_cat:
                continue

            cat_name = cat_map[cat_slug].name if cat_slug in cat_map else "Outros assuntos úteis"
            group_articles = group_map.get(article.duplicate_group or "", [article])
            sources = self._collect_unique_sources(group_articles)
            if not sources:
                self.logger.warning(
                    "Matéria '%s' descartada na auditoria editorial: sem fonte válida.",
                    article.title[:60],
                )
                continue

            confidence, limitation = self._assess_confirmation(article, sources)

            if article.is_demo:
                headline = article.title
                subtitle = f"Registro demonstrativo na editoria {cat_name}."
                body = article.content_text or article.summary_original or article.title
                why_it_matters = (
                    "Exemplo demonstrativo de como o Radar Útil destaca o impacto prático "
                    "em edições reais."
                )
                ai_synthesized = False
            elif self.intelligence.ai_available and ai_calls < max_ai_stories:
                ai_calls += 1
                headline, subtitle, body, why_it_matters, ai_synthesized = (
                    self.intelligence.synthesize_story(
                        title=article.title,
                        summary_original=article.summary_original,
                        content_text=article.content_text,
                        source_name=article.source_name,
                        category_name=cat_name,
                    )
                )
            else:
                headline, subtitle, body, why_it_matters, ai_synthesized = (
                    self.intelligence._fallback_extractive(
                        title=article.title,
                        summary_original=article.summary_original,
                        content_text=article.content_text,
                        source_name=article.source_name,
                        category_name=cat_name,
                    )
                )
                if not is_portuguese(article.language):
                    headline = self.translator.translate(headline, source_lang=article.language)
                    if subtitle:
                        subtitle = self.translator.translate(subtitle, source_lang=article.language)
                    if body:
                        body = self.translator.translate(body, source_lang=article.language)
                    if why_it_matters:
                        why_it_matters = self.translator.translate(why_it_matters, source_lang=article.language)

            story = PublishedStory(
                id=article.id,
                headline=headline,
                subtitle=subtitle,
                body=body,
                why_it_matters=why_it_matters,
                category=cat_slug,
                category_name=cat_name,
                published_at=article.published_at,
                event_date=article.event_date,
                sources=sources,
                confidence_level=confidence,
                confirmation_limitation=limitation,
                editorial_score=article.editorial_score or 70.0,
                image_url=article.image_url or next((a.image_url for a in group_articles if a.image_url), None),
                ai_synthesized=ai_synthesized,
                is_demo=article.is_demo,
            )
            stories.append(story)
            per_cat_counter[cat_slug] = per_cat_counter.get(cat_slug, 0) + 1

        stories.sort(key=lambda s: s.editorial_score, reverse=True)
        self._backfill_missing_images(stories)
        headlines = stories[:max_headlines]

        editorial_summary, trends, discoveries = self.intelligence.build_edition_intelligence(
            stories=stories,
            is_demo=(edition_type == EditionType.DEMO),
        )

        return Edition(
            id=edition_id,
            created_at=datetime.now(timezone.utc),
            period_start=period_start,
            period_end=period_end,
            timezone=self.config.timezone_name,
            stories=stories,
            headlines=headlines,
            editorial_summary=editorial_summary,
            trends=trends,
            discoveries=discoveries,
            source_audit=source_audit,
            edition_type=edition_type,
            ai_enabled=self.intelligence.ai_available and edition_type == EditionType.REAL,
        )

    def _backfill_missing_images(self, stories: list[PublishedStory]) -> None:
        """Busca og:image / twitter:image apenas para matérias aprovadas ainda sem imagem."""
        missing = [s for s in stories if not s.image_url and not s.is_demo and s.sources]
        if not missing:
            return
        try:
            import httpx
            from bs4 import BeautifulSoup
        except Exception:
            return

        headers = {
            "User-Agent": "Mozilla/5.0 (compatible; NovoNexoBot/1.0)",
            "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.1",
        }
        with httpx.Client(timeout=8.0, follow_redirects=True, max_redirects=4, headers=headers) as client:
            for story in missing:
                url = story.sources[0].url
                safe, _ = is_safe_public_url(url, resolve_dns=False)
                if not safe:
                    continue
                try:
                    resp = client.get(url)
                    if resp.status_code >= 400 or "html" not in resp.headers.get("content-type", "").lower():
                        continue
                    soup = BeautifulSoup(resp.text[:180_000], "html.parser")
                    for attrs in (
                        {"property": "og:image"},
                        {"property": "og:image:secure_url"},
                        {"name": "twitter:image"},
                        {"name": "twitter:image:src"},
                    ):
                        tag = soup.find("meta", attrs=attrs)
                        if tag and tag.get("content"):
                            candidate = str(tag["content"]).strip()
                            ok, _ = is_safe_public_url(candidate, resolve_dns=False)
                            if ok:
                                story.image_url = candidate
                                break
                except Exception as exc:
                    self.logger.debug("Fallback og:image falhou para '%s': %s", story.headline[:50], exc)

    @staticmethod
    def _collect_unique_sources(group_articles: list[Article]) -> list[StorySource]:
        seen_urls: set[str] = set()
        sources: list[StorySource] = []
        for art in group_articles:
            if art.url in seen_urls:
                continue
            seen_urls.add(art.url)
            sources.append(
                StorySource(
                    name=art.source_name,
                    url=art.url,
                    domain=art.source_domain,
                    quality=art.source_quality,
                    published_at=art.published_at,
                )
            )
        return sources

    @staticmethod
    def _assess_confirmation(
        article: Article, sources: list[StorySource]
    ) -> tuple[ConfidenceLevel, Optional[str]]:
        unique_domains = {s.domain for s in sources}
        has_level_a = any(s.quality == SourceQuality.LEVEL_A for s in sources)
        has_http_issue = bool(article.http_status and article.http_status >= 400)

        if len(unique_domains) >= 2 and has_level_a and not has_http_issue:
            return ConfidenceLevel.HIGH, None
        if len(unique_domains) >= 2 and not has_http_issue:
            return ConfidenceLevel.HIGH, None

        notes: list[str] = []
        if len(unique_domains) == 1:
            if has_level_a:
                notes.append(
                    "Baseado em fonte primária ou de referência única; sem segunda confirmação independente registrada."
                )
                level = ConfidenceLevel.MEDIUM
            else:
                notes.append(
                    "Fonte única sem confirmação independente adicional nesta apuração."
                )
                level = ConfidenceLevel.LIMITED
        else:
            level = ConfidenceLevel.MEDIUM

        if has_http_issue:
            notes.append(
                f"Verificação HTTP retornou código {article.http_status}; link mantido conforme registro do feed."
            )
            level = ConfidenceLevel.LIMITED

        if article.published_at is None:
            notes.append("Data de publicação não fornecida pela fonte.")

        return level, " ".join(notes) if notes else None
