"""Tradutor leve para garantir conteúdo sempre em português brasileiro (sem APIs pagas)."""

from __future__ import annotations

import logging
import re
import time
from typing import Optional

import httpx


_TRANSLATE_URL = "https://translate.googleapis.com/translate_a/single"


# O serviço devolve caracteres invisíveis no meio de algumas frases ("IA \u200b\u200bpode").
_INVISIBLE_RE = re.compile("[\u200b-\u200f\u2060\ufeff]")


def _strip_em_dashes(text: str) -> str:
    text = re.sub(r"[ \t]{2,}", " ", _INVISIBLE_RE.sub("", text))
    return text.replace("—", ":").replace("–", "-").strip()


# O serviço às vezes devolve português de Portugal. Só trocas sem ambiguidade e do mesmo
# gênero, para o artigo continuar certo.
_BRAZILIAN_WORDS = {
    "equipa": "equipe", "equipas": "equipes", "cancro": "câncer", "cancros": "cânceres",
    "académico": "acadêmico", "académica": "acadêmica", "académicos": "acadêmicos", "académicas": "acadêmicas",
    "fenómeno": "fenômeno", "fenómenos": "fenômenos", "económico": "econômico", "económica": "econômica",
    "económicos": "econômicos", "económicas": "econômicas", "electrão": "elétron", "electrões": "elétrons",
    "eletrão": "elétron", "eletrões": "elétrons", "protões": "prótons", "neutrões": "nêutrons",
    "facto": "fato", "factos": "fatos", "acção": "ação", "projecto": "projeto", "projectos": "projetos",
    "registo": "registro", "registos": "registros", "utilizador": "usuário", "utilizadores": "usuários",
    "telemóvel": "celular", "telemóveis": "celulares",
    "planeado": "planejado", "planeada": "planejada", "planeamento": "planejamento",
    "aterragem": "aterrissagem", "controlo": "controle", "género": "gênero", "bebé": "bebê", "bebés": "bebês",
    "génio": "gênio", "oxigénio": "oxigênio", "hidrogénio": "hidrogênio", "polémica": "polêmica",
}
_BRAZILIAN_RE = re.compile(r"\b(" + "|".join(_BRAZILIAN_WORDS) + r")\b", re.IGNORECASE)
# "estão a enfraquecer" -> "estão enfraquecendo"
_GERUND_RE = re.compile(r"\b(est(?:á|ão|ava|avam|amos)) a (\w{3,})([aei])r\b", re.IGNORECASE)


def to_brazilian(text: str) -> str:
    def swap(match: re.Match[str]) -> str:
        word = match.group(0)
        new = _BRAZILIAN_WORDS[word.lower()]
        return new[0].upper() + new[1:] if word[0].isupper() else new

    text = text.replace("gases com efeito de estufa", "gases de efeito estufa")
    return _GERUND_RE.sub(r"\1 \2\3ndo", _BRAZILIAN_RE.sub(swap, text))


def is_portuguese(language: Optional[str]) -> bool:
    if not language:
        return False
    return language.strip().lower().startswith("pt")


class TranslationError(RuntimeError):
    """A tradução não saiu: o texto original não deve ser publicado no lugar."""


class PortugueseTranslator:
    """Traduz textos de fontes estrangeiras para pt-BR com cache em memória.

    Falhou, levanta TranslationError. Depois de algumas falhas seguidas para de tentar,
    para o serviço fora do ar não travar a edição inteira.
    """

    MAX_CONSECUTIVE_FAILURES = 4

    def __init__(
        self,
        timeout_seconds: float = 10.0,
        max_retries: int = 2,
        min_interval_seconds: float = 1.0,
        logger: Optional[logging.Logger] = None,
    ) -> None:
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        # O serviço gratuito limita rajadas: um pedido por vez, com intervalo.
        self.min_interval_seconds = min_interval_seconds
        self._last_request_at = 0.0
        self.logger = logger or logging.getLogger("novo_nexo.translator")
        self._cache: dict[str, str] = {}
        self._consecutive_failures = 0

    def translate(self, text: str, source_lang: str = "auto") -> str:
        cleaned = (text or "").strip()
        if not cleaned or is_portuguese(source_lang):
            return cleaned

        if cleaned in self._cache:
            return self._cache[cleaned]

        # Limita o tamanho por chamada para evitar erro de URL longa no endpoint público.
        chunks = self._split_text(cleaned, max_chars=900)
        translated_parts: list[str] = []
        for chunk in chunks:
            translated_chunk = self._translate_chunk(chunk, source_lang=source_lang)
            translated_parts.append(translated_chunk)

        result = to_brazilian(_strip_em_dashes(" ".join(part for part in translated_parts if part)))
        self._cache[cleaned] = result
        return result

    def _translate_chunk(self, chunk: str, source_lang: str = "auto") -> str:
        sl = source_lang.split("-")[0].lower() if source_lang and source_lang != "auto" else "auto"
        params = {
            "client": "gtx",
            "sl": sl or "auto",
            "tl": "pt-BR",
            "dt": "t",
            "q": chunk,
        }
        if self._consecutive_failures >= self.MAX_CONSECUTIVE_FAILURES:
            raise TranslationError("serviço de tradução indisponível nesta execução")

        last_exc: Optional[Exception] = None
        for attempt in range(self.max_retries + 1):
            wait = self._last_request_at + self.min_interval_seconds - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            self._last_request_at = time.monotonic()
            try:
                with httpx.Client(timeout=self.timeout_seconds) as client:
                    resp = client.get(_TRANSLATE_URL, params=params)
                    if resp.status_code != 200:
                        # 302 para a página de captcha ou 429: o serviço limitou este endereço.
                        raise ValueError(f"HTTP {resp.status_code}")
                    data = resp.json()
                if isinstance(data, list) and data and isinstance(data[0], list):
                    pieces = [str(item[0]) for item in data[0] if isinstance(item, list) and item and item[0]]
                    joined = "".join(pieces).strip()
                    # Frase longa que volta idêntica não foi traduzida.
                    if joined and not (len(chunk) > 60 and joined == chunk):
                        self._consecutive_failures = 0
                        return joined
                raise ValueError("resposta sem tradução")
            except Exception as exc:
                last_exc = exc
                if attempt < self.max_retries:
                    time.sleep(3.0 * (attempt + 1))

        self._consecutive_failures += 1
        raise TranslationError(f"tradução para pt-BR falhou: {last_exc}")

    @staticmethod
    def _split_text(text: str, max_chars: int = 900) -> list[str]:
        if len(text) <= max_chars:
            return [text]
        chunks: list[str] = []
        remaining = text
        while remaining:
            if len(remaining) <= max_chars:
                chunks.append(remaining.strip())
                break
            window = remaining[:max_chars]
            cut = max(window.rfind(". "), window.rfind("! "), window.rfind("? "))
            if cut < int(max_chars * 0.4):
                cut = window.rfind(" ")
            if cut <= 0:
                cut = max_chars
            else:
                cut += 1
            chunks.append(remaining[:cut].strip())
            remaining = remaining[cut:].strip()
        return chunks
