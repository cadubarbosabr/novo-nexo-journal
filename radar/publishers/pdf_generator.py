"""Exportação opcional de edição HTML para PDF usando Playwright."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional


class PDFGenerator:
    """Converte o HTML publicado em PDF com cabeçalho, rodapé e links clicáveis."""

    def __init__(self, logger: Optional[logging.Logger] = None) -> None:
        self.logger = logger or logging.getLogger("radar_util.pdf")

    @staticmethod
    def is_available() -> tuple[bool, str]:
        try:
            import playwright  # noqa: F401
        except ImportError:
            return (
                False,
                "Playwright não instalado. Execute: pip install playwright && playwright install chromium",
            )
        return True, "Playwright instalado (verifique se Chromium está baixado com 'playwright install chromium')."

    def generate_from_html(
        self,
        html_path: Path,
        pdf_path: Optional[Path] = None,
        page_format: str = "A4",
    ) -> Optional[Path]:
        target = pdf_path or html_path.with_suffix(".pdf")
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            self.logger.warning(
                "Playwright não está instalado. Exportação PDF ignorada; HTML gerado normalmente."
            )
            return None

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                try:
                    page = browser.new_page()
                    page.goto(html_path.resolve().as_uri(), wait_until="load")
                    page.pdf(
                        path=str(target),
                        format=page_format,
                        print_background=True,
                        display_header_footer=True,
                        header_template=(
                            '<div style="font-size:8px;width:100%;padding:0 14mm;'
                            'color:#555;display:flex;justify-content:space-between;'
                            'font-family:Georgia,serif;">'
                            '<span>NOVO NEXO</span>'
                            '<span class="date"></span>'
                            '</div>'
                        ),
                        footer_template=(
                            '<div style="font-size:8px;width:100%;padding:0 14mm;'
                            'color:#555;display:flex;justify-content:space-between;'
                            'font-family:system-ui,sans-serif;">'
                            '<span>Edição local gerada pelo Novo Nexo</span>'
                            '<span>Página <span class="pageNumber"></span> de <span class="totalPages"></span></span>'
                            '</div>'
                        ),
                        margin={
                            "top": "18mm",
                            "bottom": "18mm",
                            "left": "14mm",
                            "right": "14mm",
                        },
                    )
                finally:
                    browser.close()
            self.logger.info("PDF gerado em: %s", target)
            return target
        except Exception as exc:
            self.logger.warning(
                "Falha ao exportar PDF com Playwright (%s). HTML permanece disponível em %s.",
                exc,
                html_path,
            )
            return None
