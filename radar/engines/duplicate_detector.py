"""Detecção de duplicidades em camadas e consolidação de fontes independentes."""

from __future__ import annotations

import hashlib
import re
import unicodedata
from difflib import SequenceMatcher
from typing import Optional

from radar.models import Article, PoliticalStatus, SourceQuality
from radar.url_utils import canonicalize_url


QUALITY_RANK = {
    SourceQuality.LEVEL_A: 4,
    SourceQuality.LEVEL_B: 3,
    SourceQuality.LEVEL_C: 2,
    SourceQuality.LEVEL_D: 1,
}


def normalize_title(title: str) -> str:
    """Remove acentos, pontuação e espaços extras para comparação de títulos."""
    decomposed = unicodedata.normalize("NFKD", title.lower())
    ascii_text = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    cleaned = re.sub(r"[^a-z0-9\s]", " ", ascii_text)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def _text_similarity(a: str, b: str) -> float:
    if not a or not b:
        return 0.0
    seq_ratio = SequenceMatcher(None, a, b).ratio()
    tokens_a = {w for w in a.split() if len(w) >= 4}
    tokens_b = {w for w in b.split() if len(w) >= 4}
    if not tokens_a or not tokens_b:
        return seq_ratio
    jaccard = len(tokens_a & tokens_b) / len(tokens_a | tokens_b)
    return max(seq_ratio, 0.5 * seq_ratio + 0.5 * jaccard)


class DuplicateDetector:
    """Agrupa duplicidades por URL canônica, external_id, título normalizado e similaridade."""

    def __init__(
        self,
        title_similarity_threshold: float = 0.78,
        content_similarity_threshold: float = 0.72,
    ) -> None:
        self.title_similarity_threshold = title_similarity_threshold
        self.content_similarity_threshold = content_similarity_threshold

    def deduplicate(
        self, articles: list[Article]
    ) -> tuple[list[Article], dict[str, list[Article]], int]:
        """
        Retorna:
        - lista de artigos representantes (apenas entre os APPROVED)
        - mapa duplicate_group -> lista completa de artigos do grupo
        - quantidade de duplicidades agrupadas (artigos marcados como REJECTED_DUPLICATE)
        """
        approved = [a for a in articles if a.political_status == PoliticalStatus.APPROVED]
        groups: list[list[Article]] = []

        for article in approved:
            matched_group: Optional[list[Article]] = None
            for group in groups:
                if any(self._is_duplicate(article, existing) for existing in group):
                    matched_group = group
                    break
            if matched_group is not None:
                matched_group.append(article)
            else:
                groups.append([article])

        representatives: list[Article] = []
        group_map: dict[str, list[Article]] = {}
        duplicates_count = 0

        for group in groups:
            # Escolhe a melhor fonte primária / mais completa
            ranked = sorted(
                group,
                key=lambda a: (
                    QUALITY_RANK.get(a.source_quality, 0),
                    len(a.content_text or ""),
                    len(a.summary_original or ""),
                    1 if a.published_at else 0,
                ),
                reverse=True,
            )
            primary = ranked[0]
            group_id = "grp_" + hashlib.sha256(
                canonicalize_url(primary.url).encode("utf-8")
            ).hexdigest()[:10]

            primary.duplicate_group = group_id
            representatives.append(primary)
            group_map[group_id] = ranked

            for duplicate in ranked[1:]:
                duplicate.duplicate_group = group_id
                duplicate.political_status = PoliticalStatus.REJECTED_DUPLICATE
                duplicate.verification_notes.append(
                    f"Agrupado como duplicidade de '{primary.title[:60]}' ({group_id})."
                )
                duplicates_count += 1

        return representatives, group_map, duplicates_count

    def _is_duplicate(self, a: Article, b: Article) -> bool:
        # Camada 1: URL canônica
        if canonicalize_url(a.url) == canonicalize_url(b.url):
            return True

        # Camada 2: Identificador externo da mesma fonte
        if (
            a.external_id
            and b.external_id
            and a.source_domain == b.source_domain
            and a.external_id == b.external_id
        ):
            return True

        # Camada 3: Título normalizado idêntico
        norm_a = normalize_title(a.title)
        norm_b = normalize_title(b.title)
        if norm_a and norm_a == norm_b:
            return True

        # Camada 4: Similaridade textual de título e descrição
        title_sim = _text_similarity(norm_a, norm_b)
        if title_sim >= self.title_similarity_threshold:
            return True

        if title_sim >= 0.62 and a.summary_original and b.summary_original:
            desc_a = normalize_title(a.summary_original[:300])
            desc_b = normalize_title(b.summary_original[:300])
            if _text_similarity(desc_a, desc_b) >= self.content_similarity_threshold:
                return True

        return False
