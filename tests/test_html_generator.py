"""Testes obrigatórios de publicação HTML (Seção 21.4)."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

from radar.config import load_config
from radar.models import (
    ConfidenceLevel,
    Edition,
    EditionType,
    PublishedStory,
    SourceQuality,
    StorySource,
)
from radar.publishers.html_generator import HTMLGenerator


def _sample_story(url: str = "https://nature.com/articles/demo?a=1&b=2") -> PublishedStory:
    return PublishedStory(
        id="st_001",
        headline="Descoberta em catalisadores reduz custo de hidrogênio verde",
        subtitle="Estudo publicado em periódico científico detalha novo composto metálico.",
        body="Pesquisadores demonstraram redução de 35% na necessidade de metais nobres em eletrolisadores.",
        why_it_matters="A redução de custo viabiliza projetos industriais de maior escala.",
        category="science",
        category_name="Ciência e pesquisa",
        published_at=datetime(2026, 12, 17, 11, 0, 0, tzinfo=timezone.utc),
        sources=[
            StorySource(
                name="Nature",
                url=url,
                domain="nature.com",
                quality=SourceQuality.LEVEL_A,
            )
        ],
        confidence_level=ConfidenceLevel.MEDIUM,
        editorial_score=86.5,
    )


def test_generates_valid_offline_html_with_sources_and_omits_empty_categories(tmp_path: Path) -> None:
    cfg = load_config(Path(__file__).resolve().parent.parent)
    now = datetime(2026, 12, 17, 12, 0, 0, tzinfo=timezone.utc)
    story = _sample_story()
    edition = Edition(
        id="ed_test_1",
        created_at=now,
        period_start=now - timedelta(hours=24),
        period_end=now,
        timezone="America/Sao_Paulo",
        stories=[story],
        headlines=[story],
        editorial_summary="Resumo factual de teste.",
        edition_type=EditionType.REAL,
    )

    gen = HTMLGenerator()
    out_file = gen.generate(edition, cfg.categories, tmp_path)
    assert out_file.exists()
    html = out_file.read_text(encoding="utf-8")

    # HTML5 válido, pt-BR, CSS embutido, sem dependência externa
    assert "<!DOCTYPE html>" in html
    assert '<html lang="pt-BR">' in html
    assert "<style>" in html
    assert "https://fonts.googleapis.com" not in html
    assert "<script src=" not in html

    # Leitura lateral em formato de jornal com virada 3D embutida (100% offline)
    assert "book-mode" in html
    assert "newspaper-sheet" in html
    assert "flipForward" in html
    assert "btn-mode-toggle" in html

    # Experiência mobile-friendly embutida (barra inferior, sumário de cadernos, ajuste de fonte, progresso)
    assert "viewport-fit=cover" in html
    assert "mobile-bottom-bar" in html
    assert "cadernos-drawer" in html
    assert "btn-font-dec" in html
    assert "btn-font-inc" in html
    assert "reading-progress-fill" in html
    assert "is-active-page" in html

    # Fonte presente e URL escapada (& -> &amp;)
    assert "Nature" in html
    assert "https://nature.com/articles/demo?a=1&amp;b=2" in html

    # Categoria com conteúdo aparece; categorias vazias são omitidas
    assert "Ciência e pesquisa" in html
    assert 'id="sec-catholic"' not in html
    assert 'id="sec-sports_entertainment"' not in html


def test_demo_edition_displays_prominent_warning() -> None:
    cfg = load_config(Path(__file__).resolve().parent.parent)
    now = datetime(2026, 12, 17, 12, 0, 0, tzinfo=timezone.utc)
    story = _sample_story()
    story.is_demo = True
    edition = Edition(
        id="demo_test_1",
        created_at=now,
        period_start=now - timedelta(hours=24),
        period_end=now,
        timezone="America/Sao_Paulo",
        stories=[story],
        headlines=[story],
        editorial_summary="EDIÇÃO DE DEMONSTRAÇÃO.",
        edition_type=EditionType.DEMO,
    )

    gen = HTMLGenerator()
    html = gen.render_html(edition, cfg.categories)
    assert "EDIÇÃO DE DEMONSTRAÇÃO" in html
    assert "demo-banner" in html


def test_empty_edition_informs_absence_of_approved_content() -> None:
    cfg = load_config(Path(__file__).resolve().parent.parent)
    now = datetime(2026, 12, 17, 12, 0, 0, tzinfo=timezone.utc)
    edition = Edition(
        id="empty_test_1",
        created_at=now,
        period_start=now - timedelta(hours=24),
        period_end=now,
        timezone="America/Sao_Paulo",
        stories=[],
        headlines=[],
        editorial_summary="Nenhuma matéria aprovada.",
        edition_type=EditionType.REAL,
    )

    gen = HTMLGenerator()
    html = gen.render_html(edition, cfg.categories)
    assert "Nenhuma matéria aprovada no período" in html


def test_atlas_broadsheet_offline_html_injection_and_safety(tmp_path: Path) -> None:
    import json
    import re

    cfg = load_config(Path(__file__).resolve().parent.parent)
    now = datetime(2026, 12, 18, 12, 0, 0, tzinfo=timezone.utc)
    story = _sample_story(url="https://nature.com/articles/demo?a=1&b=2")
    story.headline = "Teste de segurança </script><script>alert(1)</script>"
    edition = Edition(
        id="atlas_test_1",
        created_at=now,
        period_start=now - timedelta(hours=24),
        period_end=now,
        timezone="America/Sao_Paulo",
        stories=[story],
        headlines=[story],
        editorial_summary="Resumo Atlas Broadsheet.",
        edition_type=EditionType.REAL,
    )

    gen = HTMLGenerator(layout="atlas")
    out_file = gen.generate(edition, cfg.categories, tmp_path)
    assert out_file.exists()
    html = out_file.read_text(encoding="utf-8")

    # Offline e mobile-friendly
    assert "<!doctype html>" in html.lower()
    assert 'lang="pt-BR"' in html
    assert "viewport-fit=cover" in html
    assert "https://fonts.googleapis.com" not in html
    assert "<script src=" not in html
    assert "__EDITION_JSON__" not in html
    assert "</script><script>alert(1)" not in html

    # Payload JSON válido e intacto
    match = re.search(
        r'<script id="novo-nexo-edition-data" type="application/json">(.*?)</script>',
        html,
        re.S,
    )
    assert match is not None
    payload = json.loads(match.group(1))
    assert payload["id"] == "atlas_test_1"
    assert len(payload["stories"]) == 1
    assert payload["stories"][0]["sources"][0]["name"] == "Nature"


def test_atlas_embeds_edition_data_only_once() -> None:
    """O marcador repetido no código colocava o JSON dentro do script: 1 crase no texto apagava a página."""
    cfg = load_config(Path(__file__).resolve().parent.parent)
    now = datetime(2026, 12, 17, 12, 0, 0, tzinfo=timezone.utc)
    story = _sample_story().model_copy(update={"body": "Use o comando `npm install` para testar."})
    edition = Edition(
        id="ed_crase",
        created_at=now,
        period_start=now - timedelta(hours=24),
        period_end=now,
        timezone="America/Sao_Paulo",
        stories=[story],
        editorial_summary="Resumo factual de teste.",
        edition_type=EditionType.REAL,
    )
    html = HTMLGenerator(layout="atlas").render_html(edition, cfg.categories)
    assert html.count("`npm install`") == 1
