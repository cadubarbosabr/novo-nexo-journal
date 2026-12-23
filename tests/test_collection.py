"""Coleta: limpeza dos textos dos feeds, datas, baixo valor, equilíbrio entre fontes e tradução.

Os trechos vêm dos feeds reais de 23/12/2026.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx
import pytest

from radar.collectors.rss_collector import RSSCollector, _extract_entry_image
from radar.config import load_config
from radar.engines.curation_engine import CurationEngine
from radar.engines.editorial_engine import EditorialEngine
from radar.engines.intelligence_engine import IntelligenceEngine, _truncate_at_sentence
from radar.engines.political_filter import PoliticalFilter
from radar.engines.research_engine import ResearchEngine
from radar.engines.source_validator import SourceValidator
from radar.models import Article, PoliticalStatus, SourceConfig, SourceQuality
from radar.text_cleanup import clean_blocks
from radar.translator import PortugueseTranslator, TranslationError, to_brazilian
from radar.workflow import RadarWorkflow

ROOT = Path(__file__).resolve().parent.parent
NOW = datetime(2026, 12, 23, 9, 0, tzinfo=timezone.utc)
LOGGER = logging.getLogger("teste")


def make(title: str = "Título de uma matéria qualquer", **kw) -> Article:
    base = dict(
        id=kw.pop("id", title[:40]),
        title=title,
        url="https://exemplo.com.br/noticias/materia",
        source_name="Fonte",
        source_domain="exemplo.com.br",
        published_at=NOW - timedelta(hours=3),
        summary_original="Texto da matéria com tamanho suficiente para ser publicado sem ressalvas pelo jornal.",
        political_status=PoliticalStatus.APPROVED,
        source_quality=SourceQuality.LEVEL_B,
    )
    return Article(**{**base, **kw})


# --- Limpeza ---------------------------------------------------------------


@pytest.mark.parametrize(
    "raw, title, expected",
    [
        (  # InfoMoney
            '<p><img src="a.jpg" />Os investidores seguem monitorando as notícias de inteligência artificial (IA)</p>\n'
            '<p>The post <a href="x">Bolsas da Europa</a> appeared first on <a href="y">InfoMoney</a>.</p>',
            "Bolsas da Europa",
            ["Os investidores seguem monitorando as notícias de inteligência artificial (IA)."],
        ),
        (  # Vatican News
            '<p>O patriarca incentiva os cristãos a ter esperança no futuro.</p><p><a href="x">Leia tudo</a></p><p>&nbsp;</p>',
            "Terra Santa",
            ["O patriarca incentiva os cristãos a ter esperança no futuro."],
        ),
        (  # Tecnoblog: a segunda linha é só o link com o título
            "<p>Ferramenta usa IA para cruzar o perfil de pesquisadores com chamadas de financiamento</p>\n"
            '<p><a href="x">Plataforma encontra editais</a></p>',
            "Plataforma encontra editais",
            ["Ferramenta usa IA para cruzar o perfil de pesquisadores com chamadas de financiamento."],
        ),
        (  # MegaWhat: legenda, frase cortada e assinatura
            "<div><figure><img src='a.jpg'/><figcaption>Necessidade adicional de potência.</figcaption></figure></div>"
            "<p>A queda de uma pipa interrompeu a energia de 600 mil clientes em São Paulo. Segundo o Operador Nacional do [&#8230;]</p>"
            '<p>O post <a href="x">Queda de pipa</a> apareceu primeiro em <a href="y">MegaWhat</a>.</p>',
            "Queda de pipa",
            ["A queda de uma pipa interrompeu a energia de 600 mil clientes em São Paulo."],
        ),
        (  # Reuters no InfoMoney, com caracteres invisíveis
            "<p>SÃO PAULO, 23 \u2060Dez (Reuters) &#8211; O Brasil registrou \u200cfluxo cambial negativo em dezembro.</p>",
            "Fluxo cambial",
            ["O Brasil registrou fluxo cambial negativo em dezembro."],
        ),
        ("<p>Nature, Published online: 23 December 2026; <a href='x'>doi:10.1038/s41586</a></p>", "Artigo", []),
    ],
)
def test_clean_blocks_drops_what_is_not_news(raw: str, title: str, expected: list[str]) -> None:
    assert clean_blocks(raw, title) == expected


def test_clean_blocks_globo_plain_text_lines() -> None:
    raw = (
        '<img src="a.jpg" /><br />     São Paulo agenda reunião com Lucas para discutir renovação\n'
        "O lateral-direito Pedro Lima foi procurado por três clubes, mas deseja permanecer no São Paulo.\n"
        "+ Siga o canal ge São Paulo no WhatsApp\n"
        "Pedro Lima, do São Paulo, comemora gol contra o Mirassol, pelo Campeonato Brasileiro.\n"
        "Joisel Amaral/AGIF\n"
        "Mais do São Paulo:\n"
        "+ São Paulo libera Maik para time da Ucrânia; clube mantém porcentagem\n"
        "➡️O jogador pretende cumprir contrato com o clube e depois voltar para a Europa. Veja acima. Ele tem 24 anos."
    )
    assert clean_blocks(raw, "Três clubes procuram Pedro Lima") == [
        "O lateral-direito Pedro Lima foi procurado por três clubes, mas deseja permanecer no São Paulo.",
        "O jogador pretende cumprir contrato com o clube e depois voltar para a Europa. Ele tem 24 anos.",
    ]


def test_ordinary_sentences_survive() -> None:
    text = "O número foi divulgado pelo hospital. O recurso também deve chegar ao WhatsApp em janeiro."
    assert clean_blocks(f"<p>{text}</p>", "x") == [text]


def test_story_text_is_not_repeated_nor_glued() -> None:
    dek = "Pelo canal comercial, que leva em conta exportações, entraram US$ 1,6 bilhão."
    lead = "O Brasil registrou fluxo cambial negativo de US$ 2,6 bilhões em dezembro até o dia 18."
    build = lambda summary, content: " ".join(  # noqa: E731
        IntelligenceEngine._fallback_extractive("Fluxo cambial", summary, content, "InfoMoney", "Mercados")[1:3]
    ).strip()
    # O resumo é um trecho solto do texto: a matéria abre pelo começo de verdade.
    assert build(dek, f"{lead}\n\n{dek}").startswith(lead)
    assert build(dek, f"{lead}\n\n{dek}").count(dek) == 1
    # Linha fina sem ponto final não gruda na frase seguinte.
    assert "varejo. O Brasil" in build("Medida amplia a parcela das negociações de varejo", lead)


def test_cut_text_is_marked_as_cut() -> None:
    assert _truncate_at_sentence("palavra " * 60, 100).endswith("palavra…")


# --- Datas e páginas do feed -------------------------------------------------


def _collect(monkeypatch: pytest.MonkeyPatch, responses: dict[str, str], **source) -> list[Article]:
    monkeypatch.setattr("radar.collectors.rss_collector.is_safe_public_url", lambda *a, **k: (True, ""))

    def download(self, client, url):
        if url not in responses:
            raise ValueError("404")
        return responses[url].encode()

    monkeypatch.setattr(RSSCollector, "_download", download)
    config = SourceConfig(name="Fonte", url="https://exemplo.com/feed/", categories=["science"], **source)
    return RSSCollector(max_retries=0).collect([config])[0]


NATURE = """<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns="http://purl.org/rss/1.0/"
 xmlns:dc="http://purl.org/dc/elements/1.1/"><channel rdf:about="x"><title>Nature</title></channel>
 <item rdf:about="https://exemplo.com/a"><title>Um artigo da Nature sobre nuvens</title><link>https://exemplo.com/a</link>
 <dc:date>2026-12-22</dc:date></item></rdf:RDF>"""


def test_nature_date_is_read_and_keeps_the_same_day_in_brazil(monkeypatch: pytest.MonkeyPatch) -> None:
    (article,) = _collect(monkeypatch, {"https://exemplo.com/feed/": NATURE})
    assert article.published_date_only
    assert (article.published_at - timedelta(hours=3)).date().isoformat() == "2026-12-22"


def _rss(*items: str) -> str:
    body = "".join(
        f"<item><title>Matéria número {i}</title><link>https://exemplo.com/{i}</link></item>" for i in items
    )
    return f'<rss version="2.0"><channel><title>x</title>{body}</channel></rss>'


def test_extra_pages_are_optional_and_do_not_duplicate(monkeypatch: pytest.MonkeyPatch) -> None:
    responses = {"https://exemplo.com/feed/": _rss("1", "2"), "https://exemplo.com/feed/?paged=2": _rss("2", "3")}
    articles = _collect(monkeypatch, responses, pages=3)  # a página 3 não existe
    assert [a.title[-1] for a in articles] == ["1", "2", "3"]


@pytest.mark.parametrize("status, attempts", [(403, 1), (404, 1), (429, 3), (503, 3)])
def test_final_refusal_is_not_retried(status: int, attempts: int, monkeypatch: pytest.MonkeyPatch) -> None:
    calls = []

    def download(self, client, url):
        calls.append(url)
        request = httpx.Request("GET", url)
        raise httpx.HTTPStatusError("x", request=request, response=httpx.Response(status, request=request))

    monkeypatch.setattr("radar.collectors.rss_collector.is_safe_public_url", lambda *a, **k: (True, ""))
    monkeypatch.setattr("radar.collectors.rss_collector.time.sleep", lambda s: None)
    monkeypatch.setattr(RSSCollector, "_download", download)
    source = SourceConfig(name="Fonte", url="https://exemplo.com/feed/", categories=["science"])
    articles, audit = RSSCollector(max_retries=2).collect([source])
    assert (articles, audit[0].status, len(calls)) == ([], "ERROR", attempts)


def test_logo_is_not_the_story_photo() -> None:
    html = (
        '<img src="https://cdn.exemplo.com/images/logo-agenciabrasil.svg">'
        '<img src="https://agenciabrasil.ebc.com.br/ebc.png?id=1713103&o=rss">'
        '<img src="https://imagens.exemplo.com/2026/12/logo-google.jpg">'
    )
    assert _extract_entry_image({"summary": html}).endswith("logo-google.jpg")
    assert _extract_entry_image({"summary": html[: html.index(">") + 1]}) is None
    photo = "https://imagens.ebc.com.br/1170x700/foto.jpg"
    assert _extract_entry_image({"summary": html, "imagem-destaque": photo}) == photo


@pytest.mark.parametrize(
    "url, larger",
    [
        ("https://www.infomoney.com.br/a.jpg?fit=300%2C171&quality=70", "https://www.infomoney.com.br/a.jpg?fit=1200%2C1200&quality=70"),
        ("https://scx1.b-cdn.net/csz/news/tmb/2026/a.jpg", "https://scx1.b-cdn.net/csz/news/800a/2026/a.jpg"),
        ("https://files.tecnoblog.net/a.jpg", "https://files.tecnoblog.net/a.jpg"),
    ],
)
@pytest.mark.parametrize("status", [200, 404])
def test_thumbnail_is_enlarged_only_when_the_larger_photo_exists(
    url: str, larger: str, status: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    class Client:
        def __init__(self, **kw): ...
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def head(self, target):
            return httpx.Response(status, headers={"content-type": "image/jpeg"})

    monkeypatch.setattr("radar.engines.editorial_engine.httpx.Client", Client)
    config = load_config(ROOT)
    story = type("S", (), {"image_url": url})()
    EditorialEngine(config, IntelligenceEngine())._enlarge_thumbnails([story])
    assert story.image_url == (larger if status == 200 else url)


def _validate(article: Article, **kw) -> PoliticalStatus:
    validator = SourceValidator(**kw)
    validator.validate([article], period_start=NOW - timedelta(hours=24), period_end=NOW)
    return article.political_status


@pytest.mark.parametrize("day, ok", [(21, False), (22, True), (23, True), (24, False)])
def test_date_only_article_is_compared_by_day(day: int, ok: bool, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("radar.engines.source_validator.is_safe_public_url", lambda *a, **k: (True, ""))
    article = make(published_at=datetime(2026, 12, day, 12, tzinfo=timezone.utc), published_date_only=True)
    assert (_validate(article) == PoliticalStatus.APPROVED) is ok


def test_slow_source_has_its_own_window(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("radar.engines.source_validator.is_safe_public_url", lambda *a, **k: (True, ""))
    old = NOW - timedelta(hours=60)
    assert _validate(make(published_at=old)) == PoliticalStatus.REJECTED_LOW_QUALITY
    assert _validate(make(published_at=old), source_windows={"Fonte": 72}) == PoliticalStatus.APPROVED


# --- Publicidade e baixo valor ------------------------------------------------


@pytest.mark.parametrize(
    "fields",
    [
        {"title": "Melhor monitor OLED: 10 modelos para comprar em 2026"},
        {"title": "Lotofácil hoje, concurso 3859: confira o resultado sorteado"},
        {"title": "+Milionária: veja os números do concurso de hoje"},
        {"title": "Sport x Piripiri - Copa Maria Bonita 2026 - Ao vivo - globoesporte.com"},
        {"title": "Ibovespa Hoje Ao Vivo: Bolsa ganha força"},
        {"title": "Author Correction: Perovskite/silicon tandem solar modules"},
        {"title": "Nova onda de calor deve atingir o Natal – Edição do dia"},
        {
            "title": "Do sonho à garagem: como financiar um veículo",
            "url": "https://g1.globo.com/carros/especial-publicitario/banco/noticia/2026/12/23/x.ghtml",
        },
        {
            "title": "Can Microfluidics Solve the Cooling Challenge?",
            "summary_original": "This article is brought to you by The Lee Company. Cooling accounts for 40 percent.",
        },
    ],
)
def test_ads_and_low_value_items_are_rejected(fields: dict, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("radar.engines.source_validator.is_safe_public_url", lambda *a, **k: (True, ""))
    assert _validate(make(**fields)) == PoliticalStatus.REJECTED_LOW_QUALITY


@pytest.mark.parametrize(
    "title",
    [
        "Clube recusa proposta milionária por atacante",
        "União Corinthians x Mogi pelo NBB: horário e onde assistir ao vivo",
        "Novo medicamento para enxaqueca deve estar disponível no início de 2027",
        "Brasil supera 3 milhões de veículos emplacados pela 1ª vez em 12 anos",
        "Correction of a genetic disease in mice opens path to therapy",
    ],
)
def test_ordinary_headlines_are_not_low_value(title: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("radar.engines.source_validator.is_safe_public_url", lambda *a, **k: (True, ""))
    assert _validate(make(title)) == PoliticalStatus.APPROVED


def test_political_tag_from_the_feed_blocks_the_story() -> None:
    political_filter = PoliticalFilter(load_config(ROOT).political_filter)
    status, _ = political_filter.evaluate_deterministic(make(tags=["Energia", "Política"]))
    assert status == PoliticalStatus.REJECTED_POLITICAL
    status, _ = political_filter.evaluate_deterministic(make(tags=["Energia", "Petrobras"]))
    assert status == PoliticalStatus.APPROVED


# --- Curadoria ----------------------------------------------------------------


def test_long_feed_text_does_not_score_higher_for_being_long() -> None:
    opening = "O clube apresentou o elenco da temporada em um evento para sócios. " * 11
    tail = " novo estudo recorde milhões bilhões global fusão aquisição lançamento pesquisa resultado"
    engine = CurationEngine()
    scores = [
        engine.score_articles([a], {}, reference_time=NOW)[0].editorial_score
        for a in (make(summary_original=opening), make(summary_original=opening + tail))
    ]
    assert scores[0] == scores[1]


def test_balance_moves_excess_of_source_and_subject_to_the_end() -> None:
    a = [make(f"Matéria {i} da fonte A", id=f"a{i}", source_name="A") for i in range(4)]
    b = [make(f"Hollywood lembra Clint Eastwood parte {i}", id=f"b{i}", source_name="B") for i in range(3)]
    order = [x.id for x in EditorialEngine._balance(a + b, max_per_source=3)]
    assert order == ["a0", "a1", "a2", "b0", "b1", "a3", "b2"]  # nada se perde


def test_events_section_needs_the_event_in_the_headline() -> None:
    config = load_config(ROOT)
    source = next(s for s in config.sources if s.name == "g1 Música")
    citing = make("Cantora fala sobre a carreira", source_name=source.name, category=source.categories[0],
                  summary_original="Ela contou bastidores de um festival antigo e de uma exposição no museu.")
    event = make("Festival de verão anuncia show de abertura", source_name=source.name, category=source.categories[0])
    ResearchEngine._assign_categories([citing, event], config.categories, config.sources)
    weekday = make("Presidente do clube pede desligamento nesta quarta-feira", source_name=source.name,
                   category=source.categories[0])
    ResearchEngine._assign_categories([weekday], config.categories, config.sources)
    assert (citing.category, event.category) == ("sports_entertainment", "world_events")
    assert weekday.category == "sports_entertainment"


def test_story_without_text_from_the_source_is_not_published() -> None:
    workflow = RadarWorkflow(load_config(ROOT))
    workflow.config.settings["network"]["extract_article_content"] = False
    empty = make("Defective human somitogenesis in the absence of HOX genes", id="vazia", summary_original=None)
    full = make("Outra matéria com texto", id="cheia")
    political_filter = PoliticalFilter(workflow.config.political_filter)
    kept = workflow._complete_short_texts([empty, full], political_filter, LOGGER)
    assert [a.id for a in kept] == ["cheia"]


# --- Tradução -------------------------------------------------------------------


def test_failed_translation_raises_and_stops_trying(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = []

    class Blocked:
        def __init__(self, **kw): ...
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def get(self, *a, **k):
            calls.append(1)
            return type("R", (), {"status_code": 302})()

    monkeypatch.setattr("radar.translator.httpx.Client", Blocked)
    monkeypatch.setattr("radar.translator.time.sleep", lambda s: None)
    translator = PortugueseTranslator(max_retries=0)
    for i in range(10):
        with pytest.raises(TranslationError):
            translator.translate(f"Text number {i}", "en")
    assert len(calls) == PortugueseTranslator.MAX_CONSECUTIVE_FAILURES


def test_translation_requests_are_spaced(monkeypatch: pytest.MonkeyPatch) -> None:
    clock, waits = [100.0], []

    class Working:
        def __init__(self, **kw): ...
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def get(self, *a, **k):
            return type("R", (), {"status_code": 200, "json": lambda self: [[["Texto \u200b\u200btraduzido"]]]})()

    def sleep(seconds):
        waits.append(round(seconds, 2))
        clock[0] += seconds

    monkeypatch.setattr("radar.translator.httpx.Client", Working)
    monkeypatch.setattr("radar.translator.time.sleep", sleep)
    monkeypatch.setattr("radar.translator.time.monotonic", lambda: clock[0])
    translator = PortugueseTranslator()
    for text in ("One", "Two", "One"):  # a terceira sai do cache
        assert translator.translate(text, "en") == "Texto traduzido"
    assert waits == [1.0]


def test_untranslated_story_gives_its_place_to_the_next_one() -> None:
    config = load_config(ROOT)
    engine = EditorialEngine(config, IntelligenceEngine())
    engine._backfill_missing_images = lambda stories: None

    def fail(text, source_lang="auto"):
        raise TranslationError("HTTP 302")

    engine.translator.translate = fail
    articles = [
        make("AI tools catch suspected paper mill submissions", id="en", language="en", category="science"),
        make("Estudo mede efeito do calor no sono", id="pt", language="pt-BR", category="science"),
    ]
    edition = engine.assemble_edition("ed", articles, {}, [], NOW - timedelta(hours=24), NOW)
    assert [s.id for s in edition.stories] == ["pt"]


@pytest.mark.parametrize(
    "text, expected",
    [
        ("As equipas estão a acelerar a descoberta do cancro", "As equipes estão acelerando a descoberta do câncer"),
        ("Desde a aterragem na Cratera Gale", "Desde a aterrissagem na Cratera Gale"),
        ("O diretor está a par do assunto", "O diretor está a par do assunto"),
    ],
)
def test_translation_uses_brazilian_portuguese(text: str, expected: str) -> None:
    assert to_brazilian(text) == expected
