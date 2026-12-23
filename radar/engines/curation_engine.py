"""Motor de pontuação editorial (0 a 100) com critérios ponderados e regras de bloqueio."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from radar.models import Article, PoliticalStatus, ScoreBreakdown, SourceQuality


RELIABILITY_SCORES = {
    SourceQuality.LEVEL_A: 95.0,
    SourceQuality.LEVEL_B: 82.0,
    SourceQuality.LEVEL_C: 66.0,
    SourceQuality.LEVEL_D: 20.0,
}

PRACTICAL_SIGNALS = (
    "lança",
    "lançamento",
    "novo",
    "nova",
    "estudo",
    "pesquisa",
    "resultado",
    "balanço",
    "produção",
    "capacidade",
    "eficiência",
    "tratamento",
    "clínico",
    "infraestrutura",
    "launch",
    "release",
    "study",
    "clinical",
    "earnings",
    "production",
    "capacity",
    "benchmark",
    "upgrade",
    "discovery",
)

IMPACT_SIGNALS = (
    "bilhão",
    "bilhões",
    "milhão",
    "milhões",
    "billion",
    "million",
    "gigawatt",
    "megawatt",
    "recorde",
    "record",
    "global",
    "breakthrough",
    "avanço",
    "descoberta",
    "fusão",
    "aquisição",
    "acquisition",
    "merger",
    "%",
)


# Fontes que mandam a matéria inteira no feed somavam mais palavras-chave só por serem longas.
SCORED_TEXT_CHARS = 700


class CurationEngine:
    """Calcula score editorial ponderado e aplica regras de aprovação/revisão/descarte."""

    def __init__(
        self,
        weights: Optional[dict[str, float]] = None,
        min_publish_score: float = 65.0,
        review_min_score: float = 50.0,
    ) -> None:
        w = weights or {}
        self.w_practical = float(w.get("practical_relevance", 0.25))
        self.w_impact = float(w.get("impact", 0.25))
        self.w_originality = float(w.get("originality", 0.20))
        self.w_reliability = float(w.get("reliability", 0.20))
        self.w_recency = float(w.get("recency", 0.10))
        self.min_publish_score = min_publish_score
        self.review_min_score = review_min_score

    def score_articles(
        self,
        representatives: list[Article],
        group_map: dict[str, list[Article]],
        reference_time: Optional[datetime] = None,
    ) -> list[Article]:
        now = reference_time or datetime.now(timezone.utc)
        approved_for_publication: list[Article] = []

        for article in representatives:
            # Filtro político e fonte mínima prevalecem sempre sobre a pontuação
            if article.political_status != PoliticalStatus.APPROVED:
                continue
            if article.source_quality == SourceQuality.LEVEL_D:
                article.political_status = PoliticalStatus.REJECTED_LOW_QUALITY
                article.verification_notes.append(
                    "Bloqueado na curadoria: fonte Nível D."
                )
                continue

            group = group_map.get(article.duplicate_group or "", [article])
            independent_domains = {a.source_domain for a in group}

            breakdown = self._compute_breakdown(article, len(independent_domains), now)
            article.score_breakdown = breakdown
            article.editorial_score = breakdown.total
            article.verification_notes.append(
                f"Score editorial: {breakdown.total:.1f}/100 ({breakdown.rationale})."
            )

            if breakdown.total >= self.min_publish_score:
                approved_for_publication.append(article)
            elif breakdown.total >= self.review_min_score:
                article.political_status = PoliticalStatus.NEEDS_REVIEW
                article.verification_notes.append(
                    f"Pontuação {breakdown.total:.1f} na faixa de revisão (50 a 64); não publicada automaticamente."
                )
            else:
                article.political_status = PoliticalStatus.REJECTED_LOW_QUALITY
                article.verification_notes.append(
                    f"Pontuação {breakdown.total:.1f} abaixo do mínimo editorial (50)."
                )

        approved_for_publication.sort(
            key=lambda a: (a.editorial_score or 0.0), reverse=True
        )
        return approved_for_publication

    def _compute_breakdown(
        self, article: Article, independent_source_count: int, now: datetime
    ) -> ScoreBreakdown:
        full_text = f"{article.summary_original or ''} {article.content_text or ''}".strip()
        text = f"{article.title} {full_text[:SCORED_TEXT_CHARS]}".lower()

        # 1. Confiabilidade (20%)
        reliability = RELIABILITY_SCORES.get(article.source_quality, 60.0)
        if independent_source_count >= 2:
            reliability = min(100.0, reliability + 8.0)
        if article.http_status and article.http_status >= 400:
            reliability = max(45.0, reliability - 10.0)

        # 2. Relevância prática (25%)
        practical_hits = sum(1 for s in PRACTICAL_SIGNALS if s in text)
        practical = min(96.0, 62.0 + practical_hits * 7.0)
        if len(full_text) >= 400:
            practical = min(98.0, practical + 6.0)

        # 3. Impacto (25%)
        impact_hits = sum(1 for s in IMPACT_SIGNALS if s in text)
        impact = min(96.0, 60.0 + impact_hits * 8.0 + (independent_source_count - 1) * 7.0)

        # 4. Originalidade (20%)
        originality = 68.0
        if article.source_quality == SourceQuality.LEVEL_A:
            originality = 88.0
        elif article.source_quality == SourceQuality.LEVEL_B:
            originality = 76.0
        if article.author:
            originality = min(96.0, originality + 5.0)
        if len(full_text) >= 140:
            originality = min(96.0, originality + 4.0)

        # 5. Atualidade (10%)
        recency = 55.0
        effective_dt = article.event_date or article.published_at
        if effective_dt is not None:
            age_hours = max(0.0, (now - effective_dt).total_seconds() / 3600.0)
            if age_hours <= 12:
                recency = 98.0
            elif age_hours <= 24:
                recency = 90.0
            elif age_hours <= 72:
                recency = 78.0
            elif age_hours <= 168:
                recency = 68.0
            else:
                recency = 55.0

        total = round(
            practical * self.w_practical
            + impact * self.w_impact
            + originality * self.w_originality
            + reliability * self.w_reliability
            + recency * self.w_recency,
            1,
        )

        rationale = (
            f"relevância={practical:.0f}, impacto={impact:.0f}, "
            f"originalidade={originality:.0f}, confiabilidade={reliability:.0f}, "
            f"atualidade={recency:.0f}, fontes_independentes={independent_source_count}"
        )
        return ScoreBreakdown(
            practical_relevance=round(practical, 1),
            impact=round(impact, 1),
            originality=round(originality, 1),
            reliability=round(reliability, 1),
            recency=round(recency, 1),
            total=total,
            rationale=rationale,
        )
