"""Validação de fontes (hierarquia A/B/C/D), datas, janela temporal e links."""

from __future__ import annotations

import logging
import re
from datetime import datetime, timedelta, timezone
from typing import Optional

import httpx

from radar.models import Article, PoliticalStatus, SourceQuality
from radar.url_utils import extract_domain, is_safe_public_url


LEVEL_A_DOMAINS = {
    "nature.com",
    "science.org",
    "sciencemag.org",
    "arxiv.org",
    "nasa.gov",
    "esa.int",
    "ieee.org",
    "spectrum.ieee.org",
    "who.int",
    "nih.gov",
    "pubmed.ncbi.nlm.nih.gov",
    "vaticannews.va",
    "bcb.gov.br",
    "ibge.gov.br",
    "anp.gov.br",
    "eia.gov",
    "iea.org",
}

LEVEL_B_DOMAINS = {
    "technologyreview.com",
    "arstechnica.com",
    "theverge.com",
    "wired.com",
    "techcrunch.com",
    "sciencedaily.com",
    "reuters.com",
    "apnews.com",
    "phys.org",
    "valor.globo.com",
    "infomoney.com.br",
    "agenciabrasil.ebc.com.br",
    "revistapesquisa.fapesp.br",
    "canaltech.com.br",
    "tecnoblog.net",
    "ge.globo.com",
}

LEVEL_D_DOMAINS = {
    "x.com",
    "twitter.com",
    "facebook.com",
    "instagram.com",
    "tiktok.com",
    "reddit.com",
    "t.me",
    "telegram.me",
    "threads.net",
    "medium.com",
    "blogspot.com",
    "tumblr.com",
    "pinterest.com",
}

COMMERCIAL_SPAM_URL_MARKERS = (
    "/promo-code",
    "/coupons",
    "/coupon",
    "/achados/",
    "/deals/",
    "/shopping/",
    "/descontos/",
    "/ofertas/",
    "/especial-publicitario/",
    "/publieditorial",
    "/conteudo-de-marca/",
    "/conteudo-patrocinado",
    "/patrocinado/",
    "/sponsored/",
    "/guias/melhor",
)

COMMERCIAL_SPAM_TITLE_MARKERS = (
    "coupons:",
    "coupon code",
    "promo code",
    "discount code",
    "% off for ",
    "em até 12x",
    "em até 10x",
    "sem juros na amazon",
    "menor preço",
    "oferta relâmpago",
    "cupom de desconto",
    "the download:",
    "our weekday newsletter",
)


# Baixo valor para o leitor: publicidade, guia de compras, loteria, página "ao vivo", errata.
LOW_VALUE_TITLE_PATTERNS = tuple(
    re.compile(pattern, re.IGNORECASE)
    for pattern in (
        r"\b(?:modelos?|opções|produtos?|aparelhos?|itens) para comprar\b|\bguia de compras?\b|\bvale a pena comprar\b",
        r"\bbest .{3,60} (?:deals?|to buy|you can buy)\b|\bgift guide\b|\bdeals?:",
        r"\b(?:publieditorial|especial publicitário|conteúdo (?:patrocinado|de marca)|sponsored)\b",
        r"\b(?:lotofácil|lotomania|quina|mega[- ]sena|mega da virada|dia de sorte|timemania|dupla sena|"
        r"super sete|loteca|loterias?)\b|\+ ?milionária\b",
        r"globoesporte\.com$|[–:|-] ?ao vivo$|^ao vivo\b|\bhoje ao vivo\b",
        r"^(?:author|publisher) correction\b|^correction to\b|^(?:retraction|editorial expression of concern)\b",
        r"\bdaily briefing\b|\bbriefing chat\b|^bem-estar #\d+|[–:-] edição do dia$",
    )
)
SPONSORED_TEXT_RE = re.compile(
    r"\b(?:this (?:article|post|content) is (?:brought to you|sponsored) by|sponsored (?:article|content|post)|"
    r"conteúdo (?:patrocinado|publicitário)|oferecimento de)\b",
    re.IGNORECASE,
)


class SourceValidator:
    """Valida hierarquia de fontes, janela temporal e acessibilidade de URLs."""

    def __init__(
        self,
        validate_http: bool = False,
        timeout_seconds: float = 4.0,
        max_http_checks: int = 30,
        exclude_undated: bool = False,
        source_windows: Optional[dict[str, int]] = None,
        user_agent: str = "RadarUtilBot/1.0 (+local-editorial-curator)",
        logger: Optional[logging.Logger] = None,
    ) -> None:
        self.validate_http = validate_http
        self.timeout_seconds = timeout_seconds
        self.max_http_checks = max_http_checks
        self.exclude_undated = exclude_undated
        # Horas de janela por fonte de baixo volume (a data original segue na matéria).
        self.source_windows = source_windows or {}
        self.user_agent = user_agent
        self.logger = logger or logging.getLogger("radar_util.validator")
        self._http_checks_done = 0

    def classify_domain(self, domain: str, fallback: SourceQuality) -> SourceQuality:
        d = domain.lower().strip()
        if any(d == item or d.endswith("." + item) for item in LEVEL_D_DOMAINS):
            return SourceQuality.LEVEL_D
        if any(d == item or d.endswith("." + item) for item in LEVEL_A_DOMAINS):
            return SourceQuality.LEVEL_A
        if any(d == item or d.endswith("." + item) for item in LEVEL_B_DOMAINS):
            return SourceQuality.LEVEL_B
        return fallback

    def validate(
        self,
        articles: list[Article],
        period_start: datetime,
        period_end: datetime,
    ) -> list[Article]:
        client: Optional[httpx.Client] = None
        if self.validate_http:
            client = httpx.Client(
                timeout=self.timeout_seconds,
                follow_redirects=True,
                max_redirects=5,
                headers={"User-Agent": self.user_agent},
            )

        try:
            for article in articles:
                if article.political_status != PoliticalStatus.APPROVED:
                    continue

                self._validate_single(article, period_start, period_end, client)
        finally:
            if client is not None:
                client.close()

        return articles

    def _validate_single(
        self,
        article: Article,
        period_start: datetime,
        period_end: datetime,
        client: Optional[httpx.Client],
    ) -> None:
        # 1. URL e domínio
        safe, reason = is_safe_public_url(article.url)
        if not safe:
            article.political_status = PoliticalStatus.REJECTED_LOW_QUALITY
            article.verification_notes.append(f"URL rejeitada: {reason}")
            return

        actual_domain = extract_domain(article.url)
        if not article.source_domain:
            article.source_domain = actual_domain

        # 2. Classificação da fonte (Nível D não pode sustentar matéria publicada)
        article.source_quality = self.classify_domain(actual_domain, article.source_quality)
        if article.source_quality == SourceQuality.LEVEL_D:
            article.political_status = PoliticalStatus.REJECTED_LOW_QUALITY
            article.verification_notes.append(
                f"Fonte classificada como Nível D ({actual_domain}); rejeitada pela política editorial."
            )
            return

        # 3. Qualidade mínima de conteúdo e bloqueio de spam comercial/cupons/afiliados
        if len(article.title.strip()) < 12:
            article.political_status = PoliticalStatus.REJECTED_LOW_QUALITY
            article.verification_notes.append("Título excessivamente curto ou incompleto.")
            return

        url_lower = article.url.lower()
        title_summary_lower = f"{article.title} {article.summary_original or ''}".lower()
        if any(m in url_lower for m in COMMERCIAL_SPAM_URL_MARKERS) or any(
            m in title_summary_lower for m in COMMERCIAL_SPAM_TITLE_MARKERS
        ):
            article.political_status = PoliticalStatus.REJECTED_LOW_QUALITY
            article.verification_notes.append(
                "Conteúdo promocional, cupom, afiliado ou boletim agregador descartado."
            )
            return

        if any(p.search(article.title.strip()) for p in LOW_VALUE_TITLE_PATTERNS) or SPONSORED_TEXT_RE.search(
            f"{article.summary_original or ''} {article.content_text or ''}"
        ):
            article.political_status = PoliticalStatus.REJECTED_LOW_QUALITY
            article.verification_notes.append(
                "Publicidade, guia de compras, loteria, transmissão ao vivo ou errata: sem valor de notícia."
            )
            return

        # 4. Validação de datas e janela temporal (nunca inventar data ausente)
        effective_date = article.event_date or article.published_at
        if effective_date is None:
            if self.exclude_undated:
                article.political_status = PoliticalStatus.REJECTED_LOW_QUALITY
                article.verification_notes.append(
                    "Data de publicação ausente; item excluído pela política de janela temporal."
                )
                return
            article.verification_notes.append(
                "Data de publicação não informada pela fonte; mantida como desconhecida."
            )
        else:
            if effective_date.tzinfo is None:
                effective_date = effective_date.replace(tzinfo=timezone.utc)
            window = self.source_windows.get(article.source_name)
            if window:
                period_start = min(period_start, period_end - timedelta(hours=window))
            if article.published_date_only and article.event_date is None:
                # Só o dia é conhecido: vale se qualquer parte dele estiver na janela.
                day_start = effective_date.replace(hour=0)
                in_window = day_start <= period_end and day_start + timedelta(days=1) > period_start
            else:
                in_window = period_start <= effective_date <= period_end
            if not in_window:
                article.political_status = PoliticalStatus.REJECTED_LOW_QUALITY
                article.verification_notes.append(
                    f"Fora da janela temporal ({effective_date.isoformat()})."
                )
                return

            if (
                article.published_at
                and article.updated_at
                and article.published_at < period_start
                and article.updated_at >= period_start
            ):
                article.political_status = PoliticalStatus.REJECTED_LOW_QUALITY
                article.verification_notes.append(
                    "Matéria antiga atualizada recentemente; não tratada como fato novo."
                )
                return

        # 5. Validação HTTP opcional (limitada para manter tempo de execução ágil; falha temporária não prova falsidade)
        if (
            client is not None
            and not article.is_demo
            and article.http_status is None
            and self._http_checks_done < self.max_http_checks
        ):
            self._http_checks_done += 1
            try:
                resp = client.head(article.url)
                if resp.status_code == 405:
                    resp = client.get(article.url)
                article.http_status = resp.status_code
                if resp.status_code >= 400:
                    article.verification_notes.append(
                        f"Link retornou HTTP {resp.status_code} na verificação; limitação registrada."
                    )
            except Exception as exc:
                article.verification_notes.append(
                    f"Falha temporária na verificação do link ({exc}); não implica falsidade."
                )
