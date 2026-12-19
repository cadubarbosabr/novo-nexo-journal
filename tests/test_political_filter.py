"""Testes obrigatórios do filtro político (Seção 21.1)."""

from __future__ import annotations

from pathlib import Path

from radar.config import load_config
from radar.engines.political_filter import PoliticalFilter
from radar.models import Article, PoliticalStatus, SourceQuality


def _make_filter() -> PoliticalFilter:
    cfg = load_config(Path(__file__).resolve().parent.parent)
    return PoliticalFilter(cfg.political_filter)


def _article(title: str, summary: str = "", content: str = "") -> Article:
    return Article(
        id="test_pol",
        title=title,
        url="https://example.org/news/item",
        source_name="Fonte Teste",
        source_domain="example.org",
        summary_original=summary,
        content_text=content or None,
        source_quality=SourceQuality.LEVEL_B,
    )


def test_rejects_election_news() -> None:
    pf = _make_filter()
    status, _ = pf.evaluate_deterministic(
        _article("Pesquisa eleitoral aponta empate técnico antes das eleições municipais")
    )
    assert status == PoliticalStatus.REJECTED_POLITICAL


def test_rejects_party_or_candidate_news() -> None:
    pf = _make_filter()
    status, _ = pf.evaluate_deterministic(
        _article("Candidato anuncia coligação com partido político para a campanha")
    )
    assert status == PoliticalStatus.REJECTED_POLITICAL


def test_rejects_institutional_dispute() -> None:
    pf = _make_filter()
    status, _ = pf.evaluate_deterministic(
        _article("Disputa institucional entre o Senado e o Supremo Tribunal Federal trava pauta")
    )
    assert status == PoliticalStatus.REJECTED_POLITICAL


def test_approves_technical_semiconductor_news() -> None:
    pf = _make_filter()
    status, _ = pf.evaluate_deterministic(
        _article(
            "Fabricante apresenta processo de litografia de 2 nanômetros para semicondutores",
            summary="Nova arquitetura de chip reduz consumo elétrico em 25% em benchmarks de data centers.",
        )
    )
    assert status == PoliticalStatus.APPROVED


def test_approves_corporate_financial_result_without_politics() -> None:
    pf = _make_filter()
    status, _ = pf.evaluate_deterministic(
        _article(
            "Empresa de logística reporta alta de 12% na receita líquida no terceiro trimestre",
            summary="Resultado financeiro foi impulsionado por automação de armazéns e redução de custos operacionais.",
        )
    )
    assert status == PoliticalStatus.APPROVED


def test_approves_technical_oil_production_news() -> None:
    pf = _make_filter()
    status, _ = pf.evaluate_deterministic(
        _article(
            "Produção de petróleo em águas ultraprofundas atinge 3,2 milhões de barris por dia",
            summary="Nova plataforma FPSO eleva eficiência operacional e capacidade de processamento de gás natural.",
        )
    )
    assert status == PoliticalStatus.APPROVED


def test_rejects_technical_news_with_indirect_political_contamination() -> None:
    pf = _make_filter()
    status, _ = pf.evaluate_deterministic(
        _article(
            "Indústria de semicondutores reage a novas sanções econômicas e tarifas comerciais",
            summary="Fabricantes avaliam impacto de decreto presidencial e guerra comercial na cadeia de chips.",
        )
    )
    assert status == PoliticalStatus.REJECTED_POLITICAL


def test_ambiguous_content_never_auto_approved() -> None:
    pf = _make_filter()
    status, _ = pf.evaluate_deterministic(
        _article(
            "Setor de telecomunicações avalia impactos de nova regulamentação de espectro",
            summary="Operadoras analisam regras técnicas e custos de adequação.",
        )
    )
    assert status in (PoliticalStatus.NEEDS_REVIEW, PoliticalStatus.REJECTED_POLITICAL)
    assert status != PoliticalStatus.APPROVED
