"""Testes das páginas de compartilhamento das matérias."""

from __future__ import annotations

from radar.models import PublishedStory, SourceQuality, StorySource
from scripts.build_pages import SITE_URL, render_share_page


def _story(**changes: object) -> PublishedStory:
    data: dict[str, object] = {
        "id": "abc123",
        "headline": 'Cientistas criam "pele" & sensor <novo>',
        "subtitle": "Linha fina da matéria.",
        "body": "Corpo da matéria.",
        "why_it_matters": "Importa.",
        "category": "science",
        "category_name": "Ciência e pesquisa",
        "sources": [
            StorySource(name="Nature", url="https://nature.com/a", domain="nature.com", quality=SourceQuality.LEVEL_A)
        ],
        "editorial_score": 80.0,
    }
    return PublishedStory(**{**data, **changes})


def test_share_page_has_story_preview_and_opens_story_in_edition() -> None:
    html = render_share_page(_story(image_url="https://nature.com/f.jpg?a=1&b=2"), "2026-12-26")
    assert 'og:title" content="Cientistas criam &quot;pele&quot; &amp; sensor &lt;novo&gt;"' in html
    assert 'og:description" content="Linha fina da matéria."' in html
    assert 'og:image" content="https://nature.com/f.jpg?a=1&amp;b=2"' in html
    assert f'og:url" content="{SITE_URL}/materias/2026-12-26/abc123.html"' in html
    assert 'location.replace("../../editions/2026/12/2026-12-26.html#materia=abc123")' in html


def test_share_page_without_photo_uses_newspaper_image() -> None:
    assert f'og:image" content="{SITE_URL}/og-image.png"' in render_share_page(_story(), "2026-12-26")
