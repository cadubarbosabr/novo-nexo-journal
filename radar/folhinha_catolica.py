"""Coleta real da Folhinha Católica (Liturgia Diária + Santo do Dia + Fase da Lua)."""

from __future__ import annotations

import logging
import re
from datetime import datetime, timezone
from typing import Any, Optional
from zoneinfo import ZoneInfo

import httpx


LITURGIA_V2_URL = "https://liturgia.up.railway.app/v2/"
SANTO_URL = "https://api-liturgia-diaria.vercel.app/santo-do-dia"
CNBB_FALLBACK_URL = "https://api-liturgia-diaria.vercel.app/"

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
    "",
    "Janeiro",
    "Fevereiro",
    "Março",
    "Abril",
    "Maio",
    "Junho",
    "Julho",
    "Agosto",
    "Setembro",
    "Outubro",
    "Novembro",
    "Dezembro",
]

LUNAR_REF_UTC = datetime(2000, 1, 6, 18, 14, tzinfo=timezone.utc)
SYNODIC_MONTH = 29.53058867


def _moon_phase(year: int, month: int, day: int) -> dict[str, str]:
    dt = datetime(year, month, day, 12, 0, tzinfo=timezone.utc)
    age = ((dt - LUNAR_REF_UTC).total_seconds() / 86400.0) % SYNODIC_MONTH
    if age < 1.85 or age >= 27.68:
        return {"name": "Lua Nova", "symbol": "🌑"}
    if age < 7.38:
        return {"name": "Lua Crescente", "symbol": "🌒"}
    if age < 9.23:
        return {"name": "Quarto Crescente", "symbol": "🌓"}
    if age < 14.77:
        return {"name": "Gibosa Crescente", "symbol": "🌔"}
    if age < 16.61:
        return {"name": "Lua Cheia", "symbol": "🌕"}
    if age < 22.15:
        return {"name": "Gibosa Minguante", "symbol": "🌖"}
    if age < 23.99:
        return {"name": "Quarto Minguante", "symbol": "🌗"}
    return {"name": "Lua Minguante", "symbol": "🌘"}


def _clean_text(raw: Optional[str], max_chars: int = 0) -> str:
    text = re.sub(r"\s+", " ", str(raw or "")).strip()
    if max_chars and len(text) > max_chars:
        cut = text[:max_chars].rfind(". ")
        if cut >= int(max_chars * 0.45):
            return text[: cut + 1].strip()
        return text[:max_chars].rstrip(",;:-") + "..."
    return text


def _extract_reading(items: Any, label: str, is_psalm: bool = False) -> Optional[dict[str, str]]:
    if not isinstance(items, list) or not items:
        return None
    item = items[0]
    if not isinstance(item, dict):
        return None
    ref = _clean_text(item.get("referencia"))
    title = _clean_text(item.get("refrao") if is_psalm else item.get("titulo"))
    text = _clean_text(item.get("texto"))
    if not ref and not title and not text:
        return None
    return {
        "label": label,
        "ref": ref,
        "title": title,
        "text": text,
    }


def fetch_folhinha_catolica(
    date_str: str,
    timezone_name: str = "America/Sao_Paulo",
    timeout_seconds: float = 10.0,
    logger: Optional[logging.Logger] = None,
) -> Optional[dict[str, Any]]:
    """Retorna os dados reais da Folhinha Católica para YYYY-MM-DD (zero dados inventados)."""
    log = logger or logging.getLogger("novo_nexo.folhinha")
    try:
        target = datetime.strptime(date_str[:10], "%Y-%m-%d").date()
    except Exception:
        try:
            target = datetime.now(ZoneInfo(timezone_name)).date()
        except Exception:
            target = datetime.now(timezone.utc).date()

    day, month, year = target.day, target.month, target.year
    weekday = DIAS_SEMANA[target.weekday()]
    month_name = MESES[month]
    moon = _moon_phase(year, month, day)

    celebration = ""
    liturgical_color = ""
    coleta = ""
    readings: list[dict[str, str]] = []
    liturgy_source = ""
    saint_title = ""
    saint_summary = ""
    saint_source = ""

    headers = {"User-Agent": "Mozilla/5.0 (compatible; NovoNexoBot/1.0)"}
    with httpx.Client(timeout=timeout_seconds, headers=headers, follow_redirects=True) as client:
        # 1. Liturgia Diária (Liturgia v2 com suporte a data específica)
        try:
            resp = client.get(
                LITURGIA_V2_URL,
                params={"dia": f"{day:02d}", "mes": f"{month:02d}", "ano": str(year)},
            )
            resp.raise_for_status()
            data = resp.json()
            if isinstance(data, dict) and data.get("liturgia"):
                celebration = _clean_text(data.get("liturgia"))
                liturgical_color = _clean_text(data.get("cor"))
                oracoes = data.get("oracoes") or {}
                if isinstance(oracoes, dict):
                    coleta = _clean_text(oracoes.get("coleta"))
                leituras = data.get("leituras") or {}
                if isinstance(leituras, dict):
                    for key, label, is_psalm in (
                        ("primeiraLeitura", "1ª Leitura", False),
                        ("salmo", "Salmo Responsorial", True),
                        ("segundaLeitura", "2ª Leitura", False),
                        ("evangelho", "Evangelho", False),
                    ):
                        rd = _extract_reading(leituras.get(key), label, is_psalm=is_psalm)
                        if rd:
                            readings.append(rd)
                liturgy_source = "Liturgia Diária / CNBB"
        except Exception as exc:
            log.warning("Falha ao buscar liturgia v2 (%s): %s", target.isoformat(), exc)

        # Fallback: API Liturgia Diária (CNBB) se v2 falhou
        if not celebration:
            try:
                resp = client.get(CNBB_FALLBACK_URL, params={"date": target.isoformat()})
                resp.raise_for_status()
                data = resp.json()
                if isinstance(data, dict):
                    celebration = _clean_text(data.get("entry_title") or data.get("title"))
                    liturgical_color = _clean_text(data.get("color"))
                    liturgy_source = _clean_text(data.get("source") or "CNBB")
            except Exception as exc:
                log.warning("Falha no fallback CNBB (%s): %s", target.isoformat(), exc)

        # 2. Santo do Dia (Canção Nova) — apenas quando a data corresponde ao dia retornado
        try:
            resp = client.get(SANTO_URL)
            resp.raise_for_status()
            data = resp.json()
            today_info = (data or {}).get("today") or {}
            if isinstance(today_info, dict) and today_info.get("title"):
                api_day = str(today_info.get("day") or "").lstrip("0")
                api_month = str(today_info.get("month") or "").lstrip("0")
                if (not api_day or api_day == str(day)) and (not api_month or api_month == str(month)):
                    saint_title = _clean_text(today_info.get("title"))
                    saint_summary = _clean_text(today_info.get("full_text"), max_chars=260)
                    saint_source = _clean_text((data or {}).get("source") or "Canção Nova")
        except Exception as exc:
            log.warning("Falha ao buscar Santo do Dia: %s", exc)

    if not celebration and not readings and not saint_title:
        return None

    return {
        "date": target.isoformat(),
        "day": f"{day:02d}",
        "month_name": month_name,
        "year": str(year),
        "weekday": weekday,
        "celebration": celebration,
        "liturgical_color": liturgical_color,
        "coleta": coleta,
        "readings": readings,
        "saint_title": saint_title,
        "saint_summary": saint_summary,
        "moon_name": moon["name"],
        "moon_symbol": moon["symbol"],
        "liturgy_source": liturgy_source,
        "saint_source": saint_source,
    }
