"""Testes de modelos, datas, validação de fontes e degradação sem provedores (Seções 21.3 e 21.5)."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

from radar.collectors.web_search_collector import TavilyWebSearchCollector
from radar.config import load_config
from radar.engines.intelligence_engine import IntelligenceEngine
from radar.engines.source_validator import SourceValidator
from radar.models import Article, PoliticalStatus, SourceQuality
from radar.publishers.pdf_generator import PDFGenerator


def test_missing_date_is_not_invented() -> None:
    article = Article(
        id="nodate_1",
        title="Estudo descreve novo material supercondutor em laboratório",
        url="https://nature.com/articles/supercondutor",
        source_name="Nature",
        source_domain="nature.com",
        published_at=None,
    )
    assert article.published_at is None
    assert article.event_date is None


def test_timezone_date_is_normalized_to_utc() -> None:
    brt = timezone(timedelta(hours=-3))
    local_dt = datetime(2026, 12, 17, 10, 0, 0, tzinfo=brt)
    article = Article(
        id="tz_1",
        title="Lançamento de satélite meteorológico amplia cobertura climática",
        url="https://nasa.gov/missions/satelite-clima",
        source_name="NASA",
        source_domain="nasa.gov",
        published_at=local_dt,
    )
    assert article.published_at is not None
    assert article.published_at.tzinfo == timezone.utc
    assert article.published_at.hour == 13


def test_out_of_window_items_are_excluded() -> None:
    now = datetime(2026, 12, 17, 12, 0, 0, tzinfo=timezone.utc)
    period_start = now - timedelta(hours=24)
    old_article = Article(
        id="old_1",
        title="Relatório antigo sobre capacidade de refino em 2024",
        url="https://iea.org/reports/refino-2024",
        source_name="IEA",
        source_domain="iea.org",
        published_at=now - timedelta(days=10),
        political_status=PoliticalStatus.APPROVED,
        source_quality=SourceQuality.LEVEL_A,
    )
    recent_article = Article(
        id="new_1",
        title="Nova turbina eólica offshore inicia testes de 18 MW",
        url="https://spectrum.ieee.org/offshore-wind-18mw",
        source_name="IEEE Spectrum",
        source_domain="spectrum.ieee.org",
        published_at=now - timedelta(hours=4),
        political_status=PoliticalStatus.APPROVED,
        source_quality=SourceQuality.LEVEL_A,
    )

    validator = SourceValidator(validate_http=False)
    validator.validate([old_article, recent_article], period_start=period_start, period_end=now)
    assert old_article.political_status == PoliticalStatus.REJECTED_LOW_QUALITY
    assert recent_article.political_status == PoliticalStatus.APPROVED


def test_level_d_source_is_rejected() -> None:
    now = datetime.now(timezone.utc)
    social_article = Article(
        id="soc_1",
        title="Postagem viral sobre suposto novo chip quântico",
        url="https://x.com/usuario/status/123456789",
        source_name="X",
        source_domain="x.com",
        published_at=now - timedelta(hours=1),
        political_status=PoliticalStatus.APPROVED,
        source_quality=SourceQuality.LEVEL_C,
    )
    validator = SourceValidator(validate_http=False)
    validator.validate([social_article], period_start=now - timedelta(hours=24), period_end=now)
    assert social_article.source_quality == SourceQuality.LEVEL_D
    assert social_article.political_status == PoliticalStatus.REJECTED_LOW_QUALITY


def test_missing_tavily_key_degrades_gracefully() -> None:
    cfg = load_config(Path(__file__).resolve().parent.parent)
    collector = TavilyWebSearchCollector(api_key=None)
    articles, audits = collector.collect(categories=cfg.enabled_categories(), period_days=1)
    assert articles == []
    assert audits == []


def test_missing_openai_key_uses_extractive_fallback_without_inventing_analysis() -> None:
    intel = IntelligenceEngine(openai_api_key=None, openai_model=None)
    assert intel.ai_available is False
    headline, subtitle, body, why, ai_used = intel.synthesize_story(
        title="Novo acelerador reduz latência de inferência em 30%",
        summary_original="Benchmark técnico publicado pelo laboratório mostra ganho de eficiência.",
        content_text=None,
        source_name="IEEE Spectrum",
        category_name="Tecnologia e inteligência artificial",
    )
    assert ai_used is False
    assert headline == "Novo acelerador reduz latência de inferência em 30%"
    assert why == ""
    assert "Benchmark técnico" in body


def test_default_config_is_local_only_without_external_apis() -> None:
    cfg = load_config(Path(__file__).resolve().parent.parent)
    assert cfg.local_only is True
    assert cfg.has_openai is False
    assert cfg.has_tavily is False


def test_missing_playwright_does_not_crash_pdf_generator(tmp_path: Path) -> None:
    html_file = tmp_path / "sample.html"
    html_file.write_text("<html><body>ok</body></html>", encoding="utf-8")
    pdf_gen = PDFGenerator()
    # Mesmo se Playwright não estiver instalado, o método retorna None ou Path sem lançar exceção.
    result = pdf_gen.generate_from_html(html_file)
    assert result is None or result.exists()
