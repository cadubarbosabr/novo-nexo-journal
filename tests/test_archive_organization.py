"""Testes da organização por ano/mês, janela de 20 dias no dropdown e índice de busca do arquivo."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

from radar.models import Edition, EditionType, PublishedStory, SourceQuality, StorySource
from scripts.build_pages import (
    ARCHIVE_DROPDOWN_DAYS,
    _build_archive_meta,
    _build_search_index,
    discover_edition_files,
    edition_site_path,
    render_redirect_page,
)


def _make_edition(date_slug: str, story_id: str, headline: str) -> Edition:
    dt = datetime.fromisoformat(f"{date_slug}T09:00:00+00:00").astimezone(timezone.utc)
    return Edition(
        id=f"ed-{date_slug}",
        created_at=dt,
        period_start=dt - timedelta(hours=24),
        period_end=dt,
        edition_type=EditionType.REAL,
        stories=[
            PublishedStory(
                id=story_id,
                headline=headline,
                subtitle="Resumo factual.",
                body="Corpo da matéria.",
                why_it_matters="Relevância prática.",
                category="science",
                category_name="Ciência e pesquisa",
                sources=[
                    StorySource(
                        name="Nature",
                        url=f"https://nature.com/{story_id}",
                        domain="nature.com",
                        quality=SourceQuality.LEVEL_A,
                    )
                ],
                editorial_score=80.0,
            )
        ],
    )


def test_edition_site_path_uses_year_and_month() -> None:
    assert edition_site_path("2026-12-28", "html") == "editions/2026/12/2026-12-28.html"
    assert edition_site_path("2027-01-05", "json") == "editions/2027/01/2027-01-05.json"
    assert edition_site_path("custom", "html") == "editions/custom.html"


def test_discover_edition_files_reads_nested_and_flat(tmp_path: Path) -> None:
    nested = tmp_path / "2026" / "12"
    nested.mkdir(parents=True)
    (nested / "2026-12-28.json").write_text("{}", encoding="utf-8")
    (tmp_path / "2026-11-30.json").write_text("{}", encoding="utf-8")
    (tmp_path / "index.json").write_text("[]", encoding="utf-8")

    found = discover_edition_files(tmp_path)
    assert [p.stem for p in found] == ["2026-12-28", "2026-11-30"]


def test_dropdown_keeps_only_last_20_days_and_search_keeps_all() -> None:
    latest = datetime(2026, 12, 28).date()
    loaded = []
    for offset in range(25):
        slug = (latest - timedelta(days=offset)).strftime("%Y-%m-%d")
        loaded.append((Path(f"{slug}.json"), slug, _make_edition(slug, f"s{offset}", f"Matéria {slug}")))

    all_entries, dropdown_entries, archived_dates = _build_archive_meta(
        loaded, window_days=ARCHIVE_DROPDOWN_DAYS
    )
    assert len(all_entries) == 25
    assert len(dropdown_entries) == 20
    assert len(archived_dates) == 5
    assert dropdown_entries[-1]["date"] == "2026-12-09"
    assert "stories_count" not in dropdown_entries[0]
    assert "2026-12-08" in archived_dates

    index = _build_search_index(loaded, archived_dates)
    assert index["total_editions"] == 25
    assert index["total_stories"] == 25
    items = index["items"]
    assert isinstance(items, list)
    archived_item = next(item for item in items if item["d"] == "2026-12-08")
    assert archived_item["a"] is True
    assert archived_item["p"] == "editions/2026/12/2026-12-08.html"
    assert archived_item["y"] == "2026"
    assert archived_item["m"] == "12"


def test_redirect_page_preserves_hash() -> None:
    html = render_redirect_page("NOVO NEXO 28/12/2026", "./2026/12/2026-12-28.html")
    assert 'location.replace("./2026/12/2026-12-28.html" + location.hash)' in html
    assert 'url=./2026/12/2026-12-28.html' in html
