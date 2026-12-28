"""Monta o diretório estático `site/` para publicação no GitHub Pages (Atlas Broadsheet)."""

from __future__ import annotations

import json
import os
import re
import shutil
import sys
from datetime import date, timedelta
from html import escape
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from radar.config import load_config  # noqa: E402
from radar.folhinha_catolica import fetch_folhinha_catolica  # noqa: E402
from radar.market_quotes import fetch_market_and_portfolio_quotes  # noqa: E402
from radar.models import Edition, PublishedStory  # noqa: E402
from radar.publishers.html_generator import HTMLGenerator  # noqa: E402


SITE_URL = os.environ.get("SITE_URL", "https://novonexo.cadubarbosa.com.br").rstrip("/")
ARCHIVE_DROPDOWN_DAYS = 20
_DATE_SLUG_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")


def parse_edition_date(date_slug: str) -> date | None:
    match = _DATE_SLUG_RE.match(date_slug)
    if not match:
        return None
    try:
        return date(int(match.group(1)), int(match.group(2)), int(match.group(3)))
    except ValueError:
        return None


def format_date_label(date_slug: str) -> str:
    if _DATE_SLUG_RE.match(date_slug):
        return f"{date_slug[8:10]}/{date_slug[5:7]}/{date_slug[0:4]}"
    return date_slug


def edition_rel_dir(date_slug: str) -> str:
    """Subdiretório YYYY/MM dentro de editions/ quando a data é válida."""
    if _DATE_SLUG_RE.match(date_slug):
        return f"{date_slug[0:4]}/{date_slug[5:7]}"
    return ""


def edition_site_path(date_slug: str, ext: str = "html") -> str:
    """Caminho relativo à raiz do site: editions/YYYY/MM/YYYY-MM-DD.<ext>."""
    rel_dir = edition_rel_dir(date_slug)
    if rel_dir:
        return f"editions/{rel_dir}/{date_slug}.{ext}"
    return f"editions/{date_slug}.{ext}"


def render_redirect_page(title: str, target: str) -> str:
    """Stub leve para manter compatibilidade com links antigos em /editions/YYYY-MM-DD.html."""
    safe_title = escape(title)
    safe_target = escape(target)
    return f"""<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta http-equiv="refresh" content="0; url={safe_target}" />
    <title>{safe_title} | NOVO NEXO</title>
    <script>location.replace("{target}" + location.hash);</script>
  </head>
  <body>
    <p><a href="{safe_target}">{safe_title}</a></p>
  </body>
</html>
"""


def render_share_page(story: PublishedStory, date_slug: str) -> str:
    """Página de compartilhamento: dá título, resumo e foto da matéria às redes e abre o jornal nela.

    As redes não executam JavaScript e ignoram o que vem depois do `#`, então um link direto
    para a edição mostraria sempre a capa do jornal na prévia.
    """
    title = escape(story.headline)
    description = escape(story.subtitle or story.body[:200])
    image = escape(story.image_url or f"{SITE_URL}/og-image.png")
    target = f"../../{edition_site_path(date_slug, 'html')}#materia={story.id}"
    return f"""<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <meta name="robots" content="noindex" />
    <title>{title} | NOVO NEXO</title>
    <meta name="description" content="{description}" />
    <meta property="og:type" content="article" />
    <meta property="og:locale" content="pt_BR" />
    <meta property="og:site_name" content="NOVO NEXO" />
    <meta property="og:url" content="{SITE_URL}/materias/{date_slug}/{story.id}.html" />
    <meta property="og:title" content="{title}" />
    <meta property="og:description" content="{description}" />
    <meta property="og:image" content="{image}" />
    <meta name="twitter:card" content="summary_large_image" />
    <script>location.replace("{target}");</script>
  </head>
  <body>
    <p><a href="{target}">{title}</a></p>
  </body>
</html>
"""


def _build_archive_meta(
    loaded_editions: list[tuple[Path, str, Edition]],
    window_days: int = ARCHIVE_DROPDOWN_DAYS,
) -> tuple[list[dict[str, object]], list[dict[str, object]], set[str]]:
    """Retorna (todas_entradas, entradas_recentes_dropdown, datas_arquivadas)."""
    latest_date: date | None = None
    for _, date_slug, _ in loaded_editions:
        parsed = parse_edition_date(date_slug)
        if parsed is not None:
            latest_date = parsed
            break

    cutoff_date: date | None = None
    if latest_date is not None:
        cutoff_date = latest_date - timedelta(days=window_days - 1)

    all_entries: list[dict[str, object]] = []
    dropdown_entries: list[dict[str, object]] = []
    archived_dates: set[str] = set()

    for _, date_slug, ed in loaded_editions:
        parsed = parse_edition_date(date_slug)
        is_archived = bool(cutoff_date and parsed and parsed < cutoff_date)
        if is_archived:
            archived_dates.add(date_slug)

        item: dict[str, object] = {
            "date": date_slug,
            "year": date_slug[0:4] if _DATE_SLUG_RE.match(date_slug) else "",
            "month": date_slug[5:7] if _DATE_SLUG_RE.match(date_slug) else "",
            "label": format_date_label(date_slug),
            "stories_count": len(ed.stories),
            "path": edition_site_path(date_slug, "html"),
            "archived": is_archived,
        }
        all_entries.append(item)
        if not is_archived:
            dropdown_entries.append(item)

    return all_entries, dropdown_entries, archived_dates


def _build_search_index(
    loaded_editions: list[tuple[Path, str, Edition]],
    archived_dates: set[str],
) -> dict[str, object]:
    """Constrói índice leve de busca cobrindo todas as edições (recentes e arquivadas)."""
    items: list[dict[str, object]] = []
    for _, date_slug, ed in loaded_editions:
        rel_html = edition_site_path(date_slug, "html")
        label = format_date_label(date_slug)
        year = date_slug[0:4] if _DATE_SLUG_RE.match(date_slug) else ""
        month = date_slug[5:7] if _DATE_SLUG_RE.match(date_slug) else ""
        is_archived = date_slug in archived_dates
        for story in ed.stories:
            subtitle = (story.subtitle or "").strip()
            if len(subtitle) > 220:
                subtitle = subtitle[:217].rstrip() + "..."
            items.append(
                {
                    "id": story.id,
                    "d": date_slug,
                    "y": year,
                    "m": month,
                    "l": label,
                    "p": rel_html,
                    "c": story.category,
                    "cn": story.category_name,
                    "h": story.headline,
                    "s": subtitle,
                    "src": [src.name for src in (story.sources or []) if src.name],
                    "a": is_archived,
                }
            )

    return {
        "updated_at": loaded_editions[0][2].created_at.isoformat() if loaded_editions else "",
        "total_editions": len(loaded_editions),
        "total_stories": len(items),
        "items": items,
    }


def discover_edition_files(editions_dir: Path) -> list[Path]:
    """Encontra JSONs de edição recursivamente (editions/YYYY/MM/*.json e legado na raiz)."""
    candidates = [
        p
        for p in editions_dir.rglob("*.json")
        if p.name.lower() != "index.json" and p.is_file()
    ]
    return sorted(candidates, key=lambda p: p.stem, reverse=True)


def build_pages(
    editions_dir: Path | None = None,
    site_dir: Path | None = None,
) -> Path:
    config = load_config(PROJECT_ROOT)
    editions_dir = editions_dir or (PROJECT_ROOT / "editions")
    site_dir = site_dir or (PROJECT_ROOT / "site")

    if site_dir.exists():
        shutil.rmtree(site_dir)
    (site_dir / "editions").mkdir(parents=True, exist_ok=True)
    (site_dir / "data").mkdir(parents=True, exist_ok=True)
    (site_dir / ".nojekyll").write_text("", encoding="utf-8")
    og_src = PROJECT_ROOT / "assets" / "og-image.png"
    if og_src.exists():
        shutil.copyfile(og_src, site_dir / "og-image.png")

    json_files = discover_edition_files(editions_dir)

    if not json_files:
        fallback = PROJECT_ROOT / "data" / "latest_edition.json"
        if fallback.exists():
            json_files = [fallback]
        else:
            raise FileNotFoundError(
                f"Nenhuma edição JSON encontrada em {editions_dir} ou {fallback}."
            )

    html_gen = HTMLGenerator(layout="atlas")
    live_quotes, portfolio_quotes = fetch_market_and_portfolio_quotes()
    if live_quotes or portfolio_quotes:
        print(
            f"Cotações coletadas: {len(live_quotes)} no topo | "
            f"{len(portfolio_quotes)} no portfólio financeiro"
        )

    loaded_editions: list[tuple[Path, str, Edition]] = []
    seen_slugs: set[str] = set()
    for json_path in json_files:
        raw_text = json_path.read_text(encoding="utf-8")
        edition = Edition.model_validate_json(raw_text)
        date_slug = json_path.stem
        if date_slug == "latest_edition":
            date_slug = edition.created_at.strftime("%Y-%m-%d")
        if date_slug in seen_slugs:
            continue
        seen_slugs.add(date_slug)
        loaded_editions.append((json_path, date_slug, edition))

    all_archive_entries, dropdown_archive_entries, archived_dates = _build_archive_meta(
        loaded_editions, window_days=ARCHIVE_DROPDOWN_DAYS
    )
    archive_by_date = {str(entry["date"]): entry for entry in all_archive_entries}

    index_entries: list[dict[str, object]] = []
    latest_html: str | None = None
    latest_json_path: Path | None = None

    for idx, (json_path, date_slug, edition) in enumerate(loaded_editions):
        if idx == 0 and live_quotes:
            edition.market_quotes = live_quotes
        meta = dict(edition.metadata or {})
        if idx == 0 and portfolio_quotes:
            meta["portfolio_quotes"] = [q.model_dump() for q in portfolio_quotes]

        current_archive = list(dropdown_archive_entries)
        if date_slug in archived_dates and date_slug in archive_by_date:
            current_archive.append(archive_by_date[date_slug])

        rel_dir = edition_rel_dir(date_slug)
        edition_root_prefix = "../../.." if rel_dir else ".."

        meta["archive"] = current_archive
        meta["archive_current"] = date_slug
        meta["archive_total_count"] = len(all_archive_entries)
        meta["archive_window_days"] = ARCHIVE_DROPDOWN_DAYS
        meta["archive_root_prefix"] = edition_root_prefix
        meta["share_base"] = f"{SITE_URL}/materias/{date_slug}"

        folhinha = fetch_folhinha_catolica(date_slug, timezone_name=edition.timezone)
        if folhinha:
            meta["folhinha_catolica"] = folhinha
            print(
                f"Folhinha Católica carregada para {date_slug}: "
                f"{folhinha.get('celebration') or folhinha.get('saint_title')}"
            )
        edition.metadata = meta

        html = html_gen.render_html(edition, config.categories)

        out_html_path = site_dir / edition_site_path(date_slug, "html")
        out_json_path = site_dir / edition_site_path(date_slug, "json")
        out_html_path.parent.mkdir(parents=True, exist_ok=True)
        out_html_path.write_text(html, encoding="utf-8")
        shutil.copyfile(json_path, out_json_path)

        # Compatibilidade retroativa: redireciona URL antiga /editions/YYYY-MM-DD.html
        if rel_dir:
            legacy_html = site_dir / "editions" / f"{date_slug}.html"
            legacy_html.write_text(
                render_redirect_page(
                    f"NOVO NEXO {format_date_label(date_slug)}",
                    f"./{rel_dir}/{date_slug}.html",
                ),
                encoding="utf-8",
            )

        share_dir = site_dir / "materias" / date_slug
        share_dir.mkdir(parents=True, exist_ok=True)
        for story in edition.stories:
            (share_dir / f"{story.id}.html").write_text(
                render_share_page(story, date_slug), encoding="utf-8"
            )

        index_entries.append(
            {
                "date": date_slug,
                "year": date_slug[0:4] if _DATE_SLUG_RE.match(date_slug) else "",
                "month": date_slug[5:7] if _DATE_SLUG_RE.match(date_slug) else "",
                "id": edition.id,
                "created_at": edition.created_at.isoformat(),
                "stories_count": len(edition.stories),
                "edition_type": edition.edition_type.value,
                "archived": date_slug in archived_dates,
                "html_url": f"./{edition_site_path(date_slug, 'html')}",
                "json_url": f"./{edition_site_path(date_slug, 'json')}",
            }
        )

        if idx == 0:
            root_meta = dict(meta)
            root_meta["archive_root_prefix"] = "."
            edition.metadata = root_meta
            latest_html = html_gen.render_html(edition, config.categories)
            latest_json_path = json_path

    if latest_html is not None:
        (site_dir / "index.html").write_text(latest_html, encoding="utf-8")
    if latest_json_path is not None:
        shutil.copyfile(latest_json_path, site_dir / "data" / "latest_edition.json")

    search_index = _build_search_index(loaded_editions, archived_dates)
    (site_dir / "data" / "search_index.json").write_text(
        json.dumps(search_index, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    (site_dir / "editions" / "index.json").write_text(
        json.dumps(index_entries, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(
        f"GitHub Pages montado em {site_dir} | "
        f"{len(index_entries)} edição(ões) ({len(dropdown_archive_entries)} no dropdown, "
        f"{len(archived_dates)} arquivadas) | "
        f"Busca: {search_index['total_stories']} matérias | Capa: {index_entries[0]['date']}"
    )
    return site_dir


if __name__ == "__main__":
    build_pages()
