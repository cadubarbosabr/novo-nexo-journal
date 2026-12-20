"""Tradutor leve para garantir conteúdo sempre em português brasileiro (sem APIs pagas)."""

from __future__ import annotations

import logging
import time
from typing import Optional

import httpx


_TRANSLATE_URL = "https://translate.googleapis.com/translate_a/single"


def _strip_em_dashes(text: str) -> str:
    return text.replace("—", ":").replace("–", "-").strip()


def is_portuguese(language: Optional[str]) -> bool:
    if not language:
        return False
    return language.strip().lower().startswith("pt")


class PortugueseTranslator:
    """Traduz textos de fontes estrangeiras para pt-BR com cache em memória e fallback seguro."""

    def __init__(
        self,
        timeout_seconds: float = 10.0,
        max_retries: int = 2,
        logger: Optional[logging.Logger] = None,
    ) -> None:
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self.logger = logger or logging.getLogger("novo_nexo.translator")
        self._cache: dict[str, str] = {}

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

        result = _strip_em_dashes(" ".join(part for part in translated_parts if part))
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
        last_exc: Optional[Exception] = None
        for attempt in range(self.max_retries + 1):
            try:
                with httpx.Client(timeout=self.timeout_seconds) as client:
                    resp = client.get(_TRANSLATE_URL, params=params)
                    resp.raise_for_status()
                    data = resp.json()
                if isinstance(data, list) and data and isinstance(data[0], list):
                    pieces = [str(item[0]) for item in data[0] if isinstance(item, list) and item and item[0]]
                    joined = "".join(pieces).strip()
                    if joined:
                        return joined
                return chunk
            except Exception as exc:
                last_exc = exc
                if attempt < self.max_retries:
                    time.sleep(0.5 * (attempt + 1))

        self.logger.warning("Tradução para pt-BR falhou (%s); mantendo texto original.", last_exc)
        return chunk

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
