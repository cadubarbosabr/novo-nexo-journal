"""Monta o diretório estático `site/` para publicação no GitHub Pages (Atlas Broadsheet)."""

from __future__ import annotations

import json
import os
import shutil
import sys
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


def render_share_page(story: PublishedStory, date_slug: str) -> str:
    """Página de compartilhamento: dá título, resumo e foto da matéria às redes e abre o jornal nela.

    As redes não executam JavaScript e ignoram o que vem depois do `#`, então um link direto
    para a edição mostraria sempre a capa do jornal na prévia.
    """
    title = escape(story.headline)
    description = escape(story.subtitle or story.body[:200])
    image = escape(story.image_url or f"{SITE_URL}/og-image.png")
    target = f"../../editions/{date_slug}.html#materia={story.id}"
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

    json_files = sorted(
        [
            p
            for p in editions_dir.glob("*.json")
            if p.name.lower() != "index.json" and p.is_file()
        ],
        key=lambda p: p.stem,
        reverse=True,
    )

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
    index_entries: list[dict[str, object]] = []
    latest_html: str | None = None
    latest_json_path: Path | None = None

    loaded_editions: list[tuple[Path, str, Edition]] = []
    for json_path in json_files:
        raw_text = json_path.read_text(encoding="utf-8")
        edition = Edition.model_validate_json(raw_text)
        date_slug = json_path.stem
        if date_slug == "latest_edition":
            date_slug = edition.created_at.strftime("%Y-%m-%d")
        loaded_editions.append((json_path, date_slug, edition))

    # Lista embutida para navegação instantânea e 100% offline entre edições anteriores.
    archive_meta = [
        {
            "date": date_slug,
            "label": (
                f"{date_slug[8:10]}/{date_slug[5:7]}/{date_slug[0:4]}"
                if len(date_slug) == 10 and date_slug[4] == "-" and date_slug[7] == "-"
                else date_slug
            ),
            "stories_count": len(ed.stories),
        }
        for _, date_slug, ed in loaded_editions
    ]

    for idx, (json_path, date_slug, edition) in enumerate(loaded_editions):
        if idx == 0 and live_quotes:
            edition.market_quotes = live_quotes
        meta = dict(edition.metadata or {})
        if idx == 0 and portfolio_quotes:
            meta["portfolio_quotes"] = [q.model_dump() for q in portfolio_quotes]
        meta["archive"] = archive_meta
        meta["archive_current"] = date_slug
        meta["share_base"] = f"{SITE_URL}/materias/{date_slug}"
        folhinha = fetch_folhinha_catolica(date_slug, timezone_name=edition.timezone)
        if folhinha:
            meta["folhinha_catolica"] = folhinha
            print(f"Folhinha Católica carregada para {date_slug}: {folhinha.get('celebration') or folhinha.get('saint_title')}")
        edition.metadata = meta
        html = html_gen.render_html(edition, config.categories)

        out_html_path = site_dir / "editions" / f"{date_slug}.html"
        out_html_path.write_text(html, encoding="utf-8")
        shutil.copyfile(json_path, site_dir / "editions" / f"{date_slug}.json")

        share_dir = site_dir / "materias" / date_slug
        share_dir.mkdir(parents=True, exist_ok=True)
        for story in edition.stories:
            (share_dir / f"{story.id}.html").write_text(
                render_share_page(story, date_slug), encoding="utf-8"
            )

        index_entries.append(
            {
                "date": date_slug,
                "id": edition.id,
                "created_at": edition.created_at.isoformat(),
                "stories_count": len(edition.stories),
                "edition_type": edition.edition_type.value,
                "html_url": f"./editions/{date_slug}.html",
                "json_url": f"./editions/{date_slug}.json",
            }
        )

        if idx == 0:
            latest_html = html
            latest_json_path = json_path

    if latest_html is not None:
        (site_dir / "index.html").write_text(latest_html, encoding="utf-8")
    if latest_json_path is not None:
        shutil.copyfile(latest_json_path, site_dir / "data" / "latest_edition.json")

    (site_dir / "editions" / "index.json").write_text(
        json.dumps(index_entries, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(
        f"GitHub Pages montado em {site_dir} | "
        f"{len(index_entries)} edição(ões) | Capa: {index_entries[0]['date']}"
    )
    return site_dir


if __name__ == "__main__":
    build_pages()
