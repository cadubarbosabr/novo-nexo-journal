"""Coleta leve e gratuita de cotações e sparklines (Yahoo Finance + AwesomeAPI)."""

from __future__ import annotations

import logging
from typing import Optional
from urllib.parse import quote

import httpx

from radar.models import MarketQuote


AWESOME_URL = "https://economia.awesomeapi.com.br/last/USD-BRL,EUR-BRL,BTC-BRL"
YAHOO_CHART_URL = "https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=1h&range=5d"

# 10 cards compactos do masthead
MASTHEAD_YAHOO_TARGETS: list[tuple[str, str, str, str, int]] = [
    ("ouro", "Ouro", "GC=F", "US$", 0),
    ("prata", "Prata", "SI=F", "US$", 2),
    ("brent", "Brent", "BZ=F", "US$", 2),
    ("nasdaq", "Nasdaq", "^IXIC", "pts", 0),
    ("ibovespa", "Ibovespa", "^BVSP", "pts", 0),
    ("europa", "Europa", "^STOXX50E", "pts", 0),
    ("asia", "Ásia", "^N225", "pts", 0),
]

# 12 cards da sessão Portfólio Financeiro (estilo topo do Yahoo Finance)
PORTFOLIO_TARGETS: list[tuple[str, str, str, str, int]] = [
    ("sp500", "S&P 500", "^GSPC", "pts", 2),
    ("dow", "Dow Jones", "^DJI", "pts", 2),
    ("nasdaq", "Nasdaq", "^IXIC", "pts", 2),
    ("ibovespa", "Ibovespa", "^BVSP", "pts", 0),
    ("europa", "Euro Stoxx 50", "^STOXX50E", "pts", 2),
    ("asia", "Nikkei 225", "^N225", "pts", 0),
    ("ouro", "Ouro", "GC=F", "US$", 2),
    ("prata", "Prata", "SI=F", "US$", 2),
    ("brent", "Petróleo Brent", "BZ=F", "US$", 2),
    ("dolar", "Dólar (USD/BRL)", "BRL=X", "R$", 4),
    ("euro", "Euro (EUR/BRL)", "EURBRL=X", "R$", 4),
    ("btc", "Bitcoin (USD)", "BTC-USD", "US$", 0),
]


def _fmt_ptbr(value: float, decimals: int = 2) -> str:
    s = f"{value:,.{decimals}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def _downsample(points: list[float], max_points: int = 18) -> list[float]:
    clean = [round(float(p), 4) for p in points if p is not None]
    if len(clean) <= max_points:
        return clean
    step = (len(clean) - 1) / float(max_points - 1)
    return [clean[round(i * step)] for i in range(max_points)]


def _fetch_yahoo_quote(
    client: httpx.Client,
    symbol: str,
    slug: str,
    label: str,
    unit: str,
    decimals: int,
    cache: dict[str, dict],
    log: logging.Logger,
) -> Optional[MarketQuote]:
    try:
        if symbol not in cache:
            url = YAHOO_CHART_URL.format(symbol=quote(symbol, safe=""))
            resp = client.get(url)
            resp.raise_for_status()
            cache[symbol] = resp.json()

        results = (cache[symbol].get("chart") or {}).get("result") or []
        if not results:
            return None
        res0 = results[0]
        meta = res0.get("meta") or {}
        price = meta.get("regularMarketPrice")
        if price is None:
            return None
        price_f = float(price)

        closes_raw = (
            ((res0.get("indicators") or {}).get("quote") or [{}])[0].get("close") or []
        )
        closes = [float(v) for v in closes_raw if v is not None]
        # Usa penúltimo fechamento ou chartPreviousClose para variação
        prev = meta.get("chartPreviousClose") or meta.get("previousClose") or (closes[0] if closes else price_f)
        prev_f = float(prev)
        diff = price_f - prev_f
        pct = (diff / prev_f * 100.0) if prev_f else 0.0

        display = _fmt_ptbr(price_f, decimals) if unit == "pts" else f"{unit} {_fmt_ptbr(price_f, decimals)}"
        sign = "+" if diff > 0 else ""
        change_abs = f"{sign}{_fmt_ptbr(diff, min(decimals, 2))}"

        return MarketQuote(
            slug=slug,
            label=label,
            symbol=symbol,
            value=display,
            change_pct=round(pct, 2),
            change_abs=change_abs,
            url=f"https://finance.yahoo.com/quote/{quote(symbol, safe='')}",
            sparkline=_downsample(closes, max_points=18),
        )
    except Exception as exc:
        log.warning("Falha ao buscar cotação '%s' (%s): %s", label, symbol, exc)
        return None


def fetch_market_and_portfolio_quotes(
    timeout_seconds: float = 8.0,
    logger: Optional[logging.Logger] = None,
) -> tuple[list[MarketQuote], list[MarketQuote]]:
    """Retorna (masthead_quotes, portfolio_quotes) sem chaves de API."""
    log = logger or logging.getLogger("novo_nexo.quotes")
    masthead: list[MarketQuote] = []
    portfolio: list[MarketQuote] = []
    yahoo_cache: dict[str, dict] = {}
    headers = {"User-Agent": "Mozilla/5.0 (compatible; NovoNexoBot/1.0)"}

    with httpx.Client(timeout=timeout_seconds, headers=headers, follow_redirects=True) as client:
        # 1. Dólar, Euro e BTC via AwesomeAPI (BRL) para o masthead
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
                masthead.append(
                    MarketQuote(
                        slug=slug,
                        label=label,
                        value=display,
                        change_pct=round(pct, 2),
                    )
                )
        except Exception as exc:
            log.warning("Falha ao buscar câmbio/BTC (AwesomeAPI): %s", exc)

        # 2. Commodities e índices globais para o masthead
        for slug, label, symbol, unit, decimals in MASTHEAD_YAHOO_TARGETS:
            q = _fetch_yahoo_quote(client, symbol, slug, label, unit, decimals, yahoo_cache, log)
            if q:
                masthead.append(q)

        # 3. Portfólio Financeiro completo (reaproveita cache do Yahoo Finance)
        for slug, label, symbol, unit, decimals in PORTFOLIO_TARGETS:
            q = _fetch_yahoo_quote(client, symbol, slug, label, unit, decimals, yahoo_cache, log)
            if q:
                portfolio.append(q)

    return masthead, portfolio


def fetch_market_quotes(
    timeout_seconds: float = 8.0,
    logger: Optional[logging.Logger] = None,
) -> list[MarketQuote]:
    masthead, _ = fetch_market_and_portfolio_quotes(timeout_seconds=timeout_seconds, logger=logger)
    return masthead
