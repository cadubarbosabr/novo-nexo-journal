"""Extração segura de conteúdo principal de artigos respeitando robots.txt e SSRF."""

from __future__ import annotations

import logging
import re
from typing import Optional
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import httpx
from bs4 import BeautifulSoup

from radar.models import Article
from radar.url_utils import is_safe_public_url


class ArticleExtractor:
    """Extrai texto principal quando permitido, sem contornar paywalls ou autenticação."""

    def __init__(
        self,
        timeout_seconds: float = 12.0,
        max_response_bytes: int = 2_097_152,
        respect_robots_txt: bool = True,
        user_agent: str = "RadarUtilBot/1.0 (+local-editorial-curator)",
        logger: Optional[logging.Logger] = None,
    ) -> None:
        self.timeout_seconds = timeout_seconds
        self.max_response_bytes = max_response_bytes
        self.respect_robots_txt = respect_robots_txt
        self.user_agent = user_agent
        self.logger = logger or logging.getLogger("radar_util.extractor")
        self._robots_cache: dict[str, Optional[RobotFileParser]] = {}

    def enrich(self, articles: list[Article], max_to_fetch: int = 25) -> list[Article]:
        """Tenta extrair texto principal para artigos sem texto completo."""
        if not articles:
            return articles

        headers = {
            "User-Agent": self.user_agent,
            "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.1",
        }

        fetched = 0
        with httpx.Client(
            timeout=self.timeout_seconds,
            follow_redirects=True,
            max_redirects=5,
            headers=headers,
        ) as client:
            for article in articles:
                if fetched >= max_to_fetch:
                    break
                if article.is_demo or article.content_text:
                    continue

                safe, reason = is_safe_public_url(article.url, resolve_dns=False)
                if not safe:
                    article.verification_notes.append(f"Extração bloqueada: {reason}")
                    continue

                if self.respect_robots_txt and not self._allowed_by_robots(client, article.url):
                    article.verification_notes.append(
                        "Extração omitida conforme robots.txt; mantido resumo do feed."
                    )
                    continue

                fetched += 1
                self._extract_one(client, article)

        return articles

    def _allowed_by_robots(self, client: httpx.Client, url: str) -> bool:
        parsed = urlparse(url)
        origin = f"{parsed.scheme}://{parsed.netloc}"
        if origin not in self._robots_cache:
            robots_url = f"{origin}/robots.txt"
            parser: Optional[RobotFileParser] = None
            try:
                resp = client.get(robots_url)
                if resp.status_code == 200 and len(resp.content) <= 262_144:
                    parser = RobotFileParser()
                    parser.parse(resp.text.splitlines())
            except Exception:
                parser = None
            self._robots_cache[origin] = parser

        parser = self._robots_cache[origin]
        if parser is None:
            return True
        try:
            return parser.can_fetch(self.user_agent, url)
        except Exception:
            return True

    def _extract_one(self, client: httpx.Client, article: Article) -> None:
        try:
            resp = client.get(article.url)
            article.http_status = resp.status_code
            if resp.status_code in (401, 402, 403):
                article.verification_notes.append(
                    f"Acesso restrito ou paywall (HTTP {resp.status_code}); mantido trecho original."
                )
                return
            if resp.status_code >= 400:
                article.verification_notes.append(
                    f"Falha temporária ao acessar URL (HTTP {resp.status_code})."
                )
                return
            if len(resp.content) > self.max_response_bytes:
                article.verification_notes.append("Página excede tamanho máximo para extração.")
                return

            content_type = resp.headers.get("content-type", "").lower()
            if "html" not in content_type:
                return

            if not article.image_url:
                og_image = self._extract_og_image(resp.text)
                if og_image:
                    article.image_url = og_image

            extracted = self._parse_main_text(resp.text)
            if extracted and len(extracted) >= 120:
                article.content_text = extracted[:4000]
            else:
                article.verification_notes.append(
                    "Texto principal curto ou inacessível; mantido resumo original."
                )
        except Exception as exc:
            article.verification_notes.append(f"Extração indisponível: {exc}")

    @staticmethod
    def _extract_og_image(html: str) -> Optional[str]:
        soup = BeautifulSoup(html, "html.parser")
        for attrs in (
            {"property": "og:image"},
            {"name": "twitter:image"},
            {"property": "og:image:secure_url"},
        ):
            tag = soup.find("meta", attrs=attrs)
            if tag and tag.get("content"):
                candidate = str(tag["content"]).strip()
                safe, _ = is_safe_public_url(candidate, resolve_dns=False)
                if safe:
                    return candidate
        return None

    @staticmethod
    def _parse_main_text(html: str) -> str:
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "noscript", "nav", "footer", "header", "aside", "form"]):
            tag.decompose()

        container = soup.find("article") or soup.find("main") or soup.body
        if container is None:
            return ""

        paragraphs = []
        for p in container.find_all("p"):
            text = re.sub(r"\s+", " ", p.get_text(" ", strip=True)).strip()
            if len(text) >= 40:
                paragraphs.append(text)
        return "\n\n".join(paragraphs[:20])
