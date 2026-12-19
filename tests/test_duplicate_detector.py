"""Testes obrigatórios de deduplicação em camadas (Seção 21.2)."""

from __future__ import annotations

from radar.engines.duplicate_detector import DuplicateDetector
from radar.models import Article, PoliticalStatus, SourceQuality
from radar.url_utils import canonicalize_url


def _approved_article(
    aid: str,
    title: str,
    url: str,
    domain: str = "example.org",
    summary: str = "",
    quality: SourceQuality = SourceQuality.LEVEL_B,
) -> Article:
    return Article(
        id=aid,
        title=title,
        url=url,
        source_name=f"Fonte {aid}",
        source_domain=domain,
        summary_original=summary or None,
        political_status=PoliticalStatus.APPROVED,
        source_quality=quality,
    )


def test_groups_identical_urls() -> None:
    dedup = DuplicateDetector()
    a1 = _approved_article(
        "1",
        "Novo telescópio mapeia exoplanetas",
        "https://science.org/article/exoplanetas",
        domain="science.org",
        quality=SourceQuality.LEVEL_A,
    )
    a2 = _approved_article(
        "2",
        "Novo telescópio mapeia exoplanetas",
        "https://science.org/article/exoplanetas/",
        domain="science.org",
        quality=SourceQuality.LEVEL_B,
    )
    reps, groups, dup_count = dedup.deduplicate([a1, a2])
    assert len(reps) == 1
    assert dup_count == 1
    assert a2.political_status == PoliticalStatus.REJECTED_DUPLICATE
    assert len(groups[reps[0].duplicate_group]) == 2


def test_normalizes_tracking_parameters() -> None:
    u1 = canonicalize_url(
        "https://arstechnica.com/tech/2026/12/chip-launch/?utm_source=rss&utm_medium=feed&fbclid=123#comments"
    )
    u2 = canonicalize_url("https://arstechnica.com/tech/2026/12/chip-launch")
    assert u1 == u2

    dedup = DuplicateDetector()
    a1 = _approved_article(
        "1",
        "Chip de 2nm entra em produção",
        "https://arstechnica.com/tech/2026/12/chip-launch/?utm_source=rss",
        domain="arstechnica.com",
    )
    a2 = _approved_article(
        "2",
        "Chip de 2nm entra em produção",
        "https://arstechnica.com/tech/2026/12/chip-launch",
        domain="arstechnica.com",
    )
    reps, _, dup_count = dedup.deduplicate([a1, a2])
    assert len(reps) == 1
    assert dup_count == 1


def test_identifies_nearly_identical_titles() -> None:
    dedup = DuplicateDetector()
    a1 = _approved_article(
        "1",
        "Nova bateria de estado sólido alcança densidade de 500 Wh/kg em testes",
        "https://nature.com/articles/bateria-500",
        domain="nature.com",
        quality=SourceQuality.LEVEL_A,
    )
    a2 = _approved_article(
        "2",
        "Nova bateria de estado sólido alcança densidade de 500 Wh/kg em testes laboratoriais",
        "https://wired.com/story/bateria-estado-solido",
        domain="wired.com",
        quality=SourceQuality.LEVEL_B,
    )
    reps, groups, dup_count = dedup.deduplicate([a1, a2])
    assert len(reps) == 1
    assert dup_count == 1
    assert reps[0].source_domain == "nature.com"
    assert len(groups[reps[0].duplicate_group]) == 2


def test_does_not_group_distinct_news_on_same_topic() -> None:
    dedup = DuplicateDetector()
    a1 = _approved_article(
        "1",
        "Laboratório europeu testa fusão nuclear com confinamento magnético aprimorado",
        "https://nature.com/articles/fusao-europa",
        domain="nature.com",
        summary="Experimento manteve plasma estável por 18 minutos em reator experimental.",
    )
    a2 = _approved_article(
        "2",
        "Usina solar no Nordeste inaugura sistema de baterias de 300 MWh para estabilizar rede",
        "https://valor.globo.com/energia/usina-solar-baterias",
        domain="valor.globo.com",
        summary="Projeto reduz cortes de geração renovável nos horários de pico noturno.",
    )
    reps, _, dup_count = dedup.deduplicate([a1, a2])
    assert len(reps) == 2
    assert dup_count == 0
