"""Motor editorial: monta matérias publicadas, audita fontes e consolida a edição."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from functools import partial
from typing import Optional

from radar.config import AppConfig
from radar.engines.intelligence_engine import IntelligenceEngine
from radar.engines.political_filter import PoliticalFilter
from radar.translator import PortugueseTranslator, is_portuguese
from radar.url_utils import is_safe_public_url
from radar.models import (
    Article,
    ConfidenceLevel,
    Edition,
    EditionType,
    PoliticalStatus,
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
        self.political_filter = PoliticalFilter(config.political_filter, logger=self.logger)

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
                foreign = not is_portuguese(article.language)
                headline, subtitle, body, why_it_matters, ai_synthesized = (
                    self.intelligence._fallback_extractive(
                        title=article.title,
                        summary_original=article.summary_original,
                        content_text=article.content_text,
                        source_name=article.source_name,
                        category_name=cat_name,
                        translate=(
                            partial(self.translator.translate, source_lang=article.language)
                            if foreign
                            else None
                        ),
                    )
                )
                if foreign and not self._passes_political_recheck(article, headline, subtitle, body):
                    continue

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

    def _passes_political_recheck(
        self, article: Article, headline: str, subtitle: str, body: str
    ) -> bool:
        """Repassa o texto traduzido pelo filtro político: as regras em português são mais amplas."""
        translated = article.model_copy(
            update={
                "title": headline,
                "summary_original": f"{subtitle} {body}".strip(),
                "content_text": None,
            }
        )
        status, reason = self.political_filter.evaluate_deterministic(translated)
        if status == PoliticalStatus.APPROVED:
            return True
        article.political_status = status
        article.verification_notes.append(f"Após a tradução: {reason}")
        self.logger.info("Matéria '%s' retirada após a tradução: %s", headline[:60], reason)
        return False

    def _backfill_missing_images(self, stories: list[PublishedStory]) -> None:
        """Busca imagem original real (og:image, twitter:image, JSON-LD, image_src) apenas para matérias aprovadas sem imagem."""
        missing = [s for s in stories if not s.image_url and not s.is_demo and s.sources]
        if not missing:
            return
        try:
            import re
            from html import unescape
            import httpx
        except Exception:
            return

        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9,pt-BR;q=0.8",
        }
        patterns = (
            r'<meta[^>]+property=["\']og:image(?::secure_url)?["\'][^>]+content=["\']([^"\']+)["\']',
            r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image(?::secure_url)?["\']',
            r'<meta[^>]+name=["\']twitter:image(?::src)?["\'][^>]+content=["\']([^"\']+)["\']',
            r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+name=["\']twitter:image(?::src)?["\']',
            r'<link[^>]+rel=["\']image_src["\'][^>]+href=["\']([^"\']+)["\']',
            r'"image"\s*:\s*\{\s*"@type"\s*:\s*"ImageObject"[^}]*"url"\s*:\s*"([^"]+)"',
            r'"image"\s*:\s*\[\s*"(https?://[^"]+)"',
            r'"image"\s*:\s*"(https?://[^"]+)"',
        )
        with httpx.Client(timeout=10.0, follow_redirects=True, max_redirects=5, headers=headers) as client:
            for story in missing:
                url = story.sources[0].url
                safe, _ = is_safe_public_url(url, resolve_dns=False)
                if not safe:
                    continue
                try:
                    resp = client.get(url)
                    if resp.status_code >= 400 or "html" not in resp.headers.get("content-type", "").lower():
                        continue
                    html = resp.text[:300_000]
                    for pat in patterns:
                        m = re.search(pat, html, re.I)
                        if not m:
                            continue
                        candidate = unescape(m.group(1)).strip()
                        if candidate.startswith("//"):
                            candidate = "https:" + candidate
                        ok, _ = is_safe_public_url(candidate, resolve_dns=False)
                        if ok:
                            story.image_url = candidate
                            break
                except Exception as exc:
                    self.logger.debug("Fallback imagem original falhou para '%s': %s", story.headline[:50], exc)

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
