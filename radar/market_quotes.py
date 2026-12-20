"""Coleta leve e gratuita de cotações para o cabeçalho do Novo Nexo."""

from __future__ import annotations

import logging
from typing import Optional
from urllib.parse import quote

import httpx

from radar.models import MarketQuote


AWESOME_URL = "https://economia.awesomeapi.com.br/last/USD-BRL,EUR-BRL,BTC-BRL"
YAHOO_CHART_URL = "https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=1d&range=2d"

YAHOO_TARGETS: list[tuple[str, str, str, str, int]] = [
    ("ouro", "Ouro", "GC=F", "US$", 0),
    ("prata", "Prata", "SI=F", "US$", 2),
    ("brent", "Brent", "BZ=F", "US$", 2),
    ("nasdaq", "Nasdaq", "^IXIC", "pts", 0),
    ("ibovespa", "Ibovespa", "^BVSP", "pts", 0),
    ("europa", "Europa", "^STOXX50E", "pts", 0),
    ("asia", "Ásia", "^N225", "pts", 0),
]


def _fmt_ptbr(value: float, decimals: int = 2) -> str:
    s = f"{value:,.{decimals}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def fetch_market_quotes(
    timeout_seconds: float = 8.0,
    logger: Optional[logging.Logger] = None,
) -> list[MarketQuote]:
    log = logger or logging.getLogger("novo_nexo.quotes")
    quotes: list[MarketQuote] = []
    headers = {"User-Agent": "Mozilla/5.0 (compatible; NovoNexoBot/1.0)"}

    with httpx.Client(timeout=timeout_seconds, headers=headers, follow_redirects=True) as client:
        # 1. Dólar, Euro e BTC via AwesomeAPI (BRL)
        try:
            resp = client.get(AWESOME_URL)
            resp.raise_for_status()
            data = resp.json()
            for key, slug, label, prefix, decimals in (
                ("USDBRL", "dolar", "Dólar", "R$", 2),
                ("EURBRL", "euro", "Euro", "R$", 2),
                ("BTCBRL", "btc", "BTC", "R$", 0),
            ):
                item = data.get(key)
                if not isinstance(item, dict) or not item.get("bid"):
                    continue
                price = float(item["bid"])
                pct = float(item.get("pctChange") or 0.0)
                if slug == "btc" and price >= 1000:
                    display = f"R$ {_fmt_ptbr(price / 1000.0, 1)}k"
                else:
                    display = f"{prefix} {_fmt_ptbr(price, decimals)}"
                quotes.append(
                    MarketQuote(
                        slug=slug,
                        label=label,
                        value=display,
                        change_pct=round(pct, 2),
                    )
                )
        except Exception as exc:
            log.warning("Falha ao buscar câmbio/BTC (AwesomeAPI): %s", exc)

        # 2. Commodities e índices globais via Yahoo Finance chart API (sem chave)
        for slug, label, symbol, unit, decimals in YAHOO_TARGETS:
            try:
                url = YAHOO_CHART_URL.format(symbol=quote(symbol, safe=""))
                resp = client.get(url)
                resp.raise_for_status()
                payload = resp.json()
                results = (payload.get("chart") or {}).get("result") or []
                if not results:
                    continue
                meta = results[0].get("meta") or {}
                price = meta.get("regularMarketPrice")
                prev = meta.get("chartPreviousClose") or meta.get("previousClose")
                if price is None:
                    continue
                price_f = float(price)
                pct = ((price_f - float(prev)) / float(prev) * 100.0) if prev else 0.0
                if unit == "pts":
                    display = _fmt_ptbr(price_f, decimals)
                else:
                    display = f"{unit} {_fmt_ptbr(price_f, decimals)}"
                quotes.append(
                    MarketQuote(
                        slug=slug,
                        label=label,
                        value=display,
                        change_pct=round(pct, 2),
                    )
                )
            except Exception as exc:
                log.warning("Falha ao buscar cotação '%s' (%s): %s", label, symbol, exc)

    return quotes
