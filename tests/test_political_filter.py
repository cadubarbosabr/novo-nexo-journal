"""Testes obrigatórios do filtro político (Seção 21.1)."""

from __future__ import annotations

from pathlib import Path

import pytest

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


# Manchetes políticas publicadas de verdade entre 18 e 23/12/2026 (URL, título, trecho do texto).
LEAKED_STORIES = [
    ("https://www.vaticannews.va/pt/mundo/news/2026-12/x.html", "2027: a nova (des)ordem mundial e os velhos desafios", ""),
    ("https://www.infomoney.com.br/economia/x/", "CNI, CNC, CNA e CNT: Adiamento da tributária contribui para transição mais segura", ""),
    ("https://www.vaticannews.va/pt/igreja/news/2026-12/x.html", "Ucrânia: igreja destruída em Zaporizhzhia. Espera pela trégua de Natal", ""),
    ("https://www.vaticannews.va/pt/papa/news/2026-12/x.html", "Papa, esperança na trégua natalina entre a Rússia e a Ucrânia", ""),
    ("https://www.infomoney.com.br/mundo/x/", "Irã proíbe venda de GTA 6 por violência, nudez e “relacionamentos não convencionais”", ""),
    ("https://tecnoblog.net/noticias/x/", "BC vai limitar transferências com dinheiro recebido à noite", ""),
    ("https://www.infomoney.com.br/politica/x/", "Faleiro assume Itamaraty com desafios de tensão com EUA e crise no Mercosul", ""),
    ("https://techcrunch.com/2026/12/21/x/", "US states secure $59M from AT&T after dual breaches", "The settlement with state attorneys general covers two breaches."),
    ("https://www.infomoney.com.br/brasil/x/", "Sesc e Senac estimam perda de R$ 589 mi com ajuste fiscal e vão reduzir serviços", ""),
    ("https://www.vaticannews.va/pt/mundo/news/2026-12/x.html", "ONU denuncia mortes de civis e ataques a equipes humanitárias na Ucrânia", ""),
    ("https://www.vaticannews.va/pt/mundo/news/2026-12/x.html", "Ataques russos matam mais um músico; violinista seguia para ensaio em Zaporizhzhia", ""),
    ("https://tecnoblog.net/noticias/x/", "Anatel bloqueia empresa após 32 mil ligações em um dia", ""),
    ("https://www.infomoney.com.br/brasil/x/", "Tarcísio anuncia bombeamento entre rios Tietê e Pinheiros para conter enchentes", ""),
    ("https://www.infomoney.com.br/mundo/x/", "Julgamento da morte de Maradona termina com pedidos de até 16 anos de prisão", ""),
    ("https://www.infomoney.com.br/brasil/x/", "Justiça manda demolir muro que bloqueia acesso a praia de Maracaípe, em Pernambuco", ""),
    ("https://www.infomoney.com.br/business/global/x/", "Irã habilita mulheres a pilotar motos. Mas elas não estão esperando permissão", ""),
    ("https://www.infomoney.com.br/politica/x/", "Brasil e EUA resolvem impasse diplomático e acertam situação de embaixadores", ""),
]


@pytest.mark.parametrize("url, title, summary", LEAKED_STORIES)
def test_rejects_political_stories_that_were_published(url: str, title: str, summary: str) -> None:
    article = _article(title, summary=summary).model_copy(update={"url": url})
    status, _ = _make_filter().evaluate_deterministic(article)
    assert status == PoliticalStatus.REJECTED_POLITICAL


@pytest.mark.parametrize(
    "title",
    [
        "Embaixadora da França visita obras em Brasília",
        "Prefeitos se reúnem em Brasília",
        "Congresso derruba veto sobre emendas",
        "Manifestantes protestam contra reforma da previdência",
        "Presidente argentino corta verbas de universidades",
        "Trégua em Gaza entra na segunda fase",
        "EUA impõem novas tarifas a carros chineses",
        "Senators question tech CEOs over child safety",
        "FCC votes to repeal net neutrality rules",
    ],
)
def test_never_approves_inflections_and_institutions(title: str) -> None:
    status, _ = _make_filter().evaluate_deterministic(_article(title))
    assert status != PoliticalStatus.APPROVED


@pytest.mark.parametrize(
    "title",
    [
        "Bia Haddad vence na estreia em Melbourne",
        "São Tarcísio, padroeiro dos coroinhas",
        "Congresso Eucarístico Nacional convida à comunhão",
        "Presidente do Palmeiras anuncia reforço",
        "Vasco protesta contra gol anulado",
        "Seleção do Irã se classifica para a Copa",
        "Atacante nato, Pedro marca mais dois",
        "Júpiter entra em oposição e fica mais brilhante",
        "Filmes candidatos ao Oscar chegam ao streaming",
        "Anvisa registra multivitamínico infantil",
    ],
)
def test_approves_lookalikes_of_political_terms(title: str) -> None:
    status, reason = _make_filter().evaluate_deterministic(_article(title))
    assert status == PoliticalStatus.APPROVED, reason


def test_url_section_is_matched_by_whole_segment() -> None:
    pf = _make_filter()
    article = _article("Fábrica amplia produção de baterias")
    blocked = article.model_copy(update={"url": "https://example.org/politica/materia/"})
    in_slug = article.model_copy(update={"url": "https://example.org/negocios/brasil/"})
    assert pf.evaluate_deterministic(blocked)[0] == PoliticalStatus.REJECTED_POLITICAL
    assert pf.evaluate_deterministic(in_slug)[0] == PoliticalStatus.APPROVED
