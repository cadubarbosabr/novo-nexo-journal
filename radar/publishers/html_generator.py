"""Gerador de publicação HTML5 em formato de jornal broadsheet com paginação real e virada lateral 3D."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any, Optional
from zoneinfo import ZoneInfo

from jinja2 import Environment, FileSystemLoader, select_autoescape

from radar.models import CategoryConfig, Edition, PublishedStory


DIAS_SEMANA = [
    "Segunda-feira",
    "Terça-feira",
    "Quarta-feira",
    "Quinta-feira",
    "Sexta-feira",
    "Sábado",
    "Domingo",
]

MESES = [
    "janeiro",
    "fevereiro",
    "março",
    "abril",
    "maio",
    "junho",
    "julho",
    "agosto",
    "setembro",
    "outubro",
    "novembro",
    "dezembro",
]


class HTMLGenerator:
    """Renderiza uma Edition em arquivo HTML5 autônomo com diagramação de jornal."""

    def __init__(
        self,
        templates_dir: Optional[Path] = None,
        layout: str = "classic",
    ) -> None:
        self.templates_dir = (
            templates_dir or Path(__file__).resolve().parent.parent / "templates"
        )
        self.layout = (layout or "classic").strip().lower()
        self.env = Environment(
            loader=FileSystemLoader(str(self.templates_dir)),
            autoescape=select_autoescape(["html", "xml"]),
            trim_blocks=True,
            lstrip_blocks=True,
        )

    def _render_atlas_html(
        self,
        edition: Edition,
        categories: list[CategoryConfig],
    ) -> str:
        tpl_path = self.templates_dir / "atlas_broadsheet.html"
        if not tpl_path.exists():
            raise FileNotFoundError(
                f"Template Atlas Broadsheet não encontrado: {tpl_path}. "
                "Execute ui/build.ps1 para compilá-lo."
            )

        # Respeita a ordem editorial configurada e garante category_name preenchido.
        cat_map = {c.slug: c for c in categories if c.enabled}
        order_map = {c.slug: c.order for c in categories}
        payload = edition.model_dump(mode="json")

        for bucket_key in ("stories", "headlines"):
            items = payload.get(bucket_key) or []
            for item in items:
                slug = item.get("category")
                if slug in cat_map and not item.get("category_name"):
                    item["category_name"] = cat_map[slug].name
            if bucket_key == "stories":
                items.sort(key=lambda x: order_map.get(x.get("category"), 999))

        import json

        raw_json = json.dumps(payload, ensure_ascii=False)
        safe_json = raw_json.replace("</script", "<\\/script").replace("<!--", "<\\!--")
        template_html = tpl_path.read_text(encoding="utf-8")
        return template_html.replace("__EDITION_JSON__", safe_json)

    def render_html(
        self,
        edition: Edition,
        categories: list[CategoryConfig],
    ) -> str:
        if self.layout == "atlas":
            return self._render_atlas_html(edition, categories)

        tz = self._get_tz(edition.timezone)
        ordered_categories = sorted(
            [c for c in categories if c.enabled], key=lambda c: c.order
        )

        # Agrupa matérias por categoria na ordem editorial, omitindo categorias vazias.
        stories_by_cat: dict[str, list[PublishedStory]] = {}
        for story in edition.stories:
            stories_by_cat.setdefault(story.category, []).append(story)

        sections: list[dict[str, Any]] = []
        seen_slugs: set[str] = set()
        for cat in ordered_categories:
            cat_stories = stories_by_cat.get(cat.slug, [])
            if not cat_stories:
                continue
            seen_slugs.add(cat.slug)
            sections.append(
                {
                    "slug": cat.slug,
                    "name": cat.name,
                    "stories": cat_stories,
                }
            )

        for slug, cat_stories in stories_by_cat.items():
            if slug in seen_slugs or not cat_stories:
                continue
            sections.append(
                {
                    "slug": slug,
                    "name": cat_stories[0].category_name,
                    "stories": cat_stories,
                }
            )

        # Paginação real de jornal: cada página interna recebe até 3 matérias
        # (1 destaque + até 2 secundárias em colunas) para manter proporção real de folha.
        pages: list[dict[str, Any]] = []
        section_page_map: dict[str, int] = {}
        story_page_map: dict[str, int] = {}

        # Página 1: Capa (manchete principal + destaques + nota do editor)
        lead_story = edition.headlines[0] if edition.headlines else (edition.stories[0] if edition.stories else None)
        secondary_headlines = [
            s for s in edition.headlines[1:5] if lead_story is None or s.id != lead_story.id
        ]
        pages.append(
            {
                "number": 1,
                "kind": "front",
                "id": "page-capa",
                "title": "Primeira Página",
                "lead_story": lead_story,
                "secondary_headlines": secondary_headlines,
            }
        )

        next_page = 2
        stories_per_page = 3
        for sec in sections:
            sec_stories: list[PublishedStory] = sec["stories"]
            section_page_map[sec["slug"]] = next_page
            for chunk_idx in range(0, len(sec_stories), stories_per_page):
                chunk = sec_stories[chunk_idx : chunk_idx + stories_per_page]
                page_id = f"sec-{sec['slug']}" if chunk_idx == 0 else f"sec-{sec['slug']}-p{chunk_idx // stories_per_page + 1}"
                for st in chunk:
                    story_page_map[st.id] = next_page
                pages.append(
                    {
                        "number": next_page,
                        "kind": "section",
                        "id": page_id,
                        "slug": sec["slug"],
                        "title": sec["name"],
                        "continued": chunk_idx > 0,
                        "lead": chunk[0],
                        "others": chunk[1:],
                    }
                )
                next_page += 1

        if edition.discoveries or edition.trends:
            section_page_map["radar"] = next_page
            pages.append(
                {
                    "number": next_page,
                    "kind": "radar",
                    "id": "page-radar",
                    "title": "Radar de Descobertas e Tendências",
                }
            )
            next_page += 1

        # Agrupa em spreads (folhas duplas de 2 páginas) para desktop
        spreads: list[dict[str, Any]] = []
        for idx in range(0, len(pages), 2):
            left = pages[idx]
            right = pages[idx + 1] if idx + 1 < len(pages) else None
            spreads.append({"index": len(spreads), "left": left, "right": right})

        def fmt_dt(dt: Optional[datetime]) -> str:
            if dt is None:
                return "Data não informada"
            local_dt = dt.astimezone(tz)
            return local_dt.strftime("%d/%m/%Y · %H:%M")

        def fmt_date(dt: Optional[datetime]) -> str:
            if dt is None:
                return "Não informada"
            local_dt = dt.astimezone(tz)
            return local_dt.strftime("%d/%m/%Y")

        def fmt_long_date(dt: datetime) -> str:
            local_dt = dt.astimezone(tz)
            weekday = DIAS_SEMANA[local_dt.weekday()]
            return f"{weekday}, {local_dt.strftime('%d/%m/%Y')}"

        template = self.env.get_template("newspaper.html")
        return template.render(
            edition=edition,
            sections=sections,
            pages=pages,
            spreads=spreads,
            total_pages=len(pages),
            section_page_map=section_page_map,
            story_page_map=story_page_map,
            fmt_dt=fmt_dt,
            fmt_date=fmt_date,
            edition_date_str=fmt_date(edition.created_at),
            edition_long_date=fmt_long_date(edition.created_at),
            period_start_str=fmt_dt(edition.period_start),
            period_end_str=fmt_dt(edition.period_end),
        )

    def generate(
        self,
        edition: Edition,
        categories: list[CategoryConfig],
        output_dir: Path,
        file_prefix: str = "NOVO_NEXO",
    ) -> Path:
        output_dir.mkdir(parents=True, exist_ok=True)
        tz = self._get_tz(edition.timezone)
        date_stamp = edition.created_at.astimezone(tz).strftime("%Y-%m-%d")
        filename = f"{file_prefix}_{date_stamp}.html"
        if edition.edition_type.value == "demo":
            candidate = output_dir / filename
            if candidate.exists():
                content_head = candidate.read_text(encoding="utf-8", errors="ignore")[:800]
                if "EDIÇÃO DE DEMONSTRAÇÃO" not in content_head:
                    filename = f"{file_prefix}_{date_stamp}_DEMO.html"

        output_path = output_dir / filename
        html = self.render_html(edition, categories)
        output_path.write_text(html, encoding="utf-8")
        return output_path

    @staticmethod
    def _get_tz(tz_name: str) -> ZoneInfo:
        try:
            return ZoneInfo(tz_name)
        except Exception:
            return ZoneInfo("UTC")
