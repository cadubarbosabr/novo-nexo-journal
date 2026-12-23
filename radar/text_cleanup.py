"""Limpeza do texto que chega dos feeds: separa a notícia do que é página em volta dela.

A decisão é por bloco (parágrafo ou linha), porque o lixo dos feeds quase sempre ocupa um
bloco inteiro: chamada "Leia tudo", "The post ... appeared first on", legenda, crédito de foto.
"""

from __future__ import annotations

import re
from html import unescape
from typing import Optional

from bs4 import BeautifulSoup


_DROP_TAGS = (
    "script style noscript svg button figure figcaption nav header footer aside form table iframe "
    "h1 h2 h3 h4 h5 h6 ul ol"
).split()
_BLOCK_TAGS = "p div blockquote section article br".split()
_LINK_START, _LINK_END = "\x01", "\x02"

_INVISIBLE_RE = re.compile("[\u200b-\u200f\u2060\ufeff\u00ad]")
_SENTENCE_END_RE = re.compile(r"[.!?][\"”’')\]]*$")
_TRUNCATED_RE = re.compile(r"(\[\s*(?:…|\.{3})\s*\]|…|\.{3})\s*$")

# Bloco inteiro descartado quando aparece em qualquer posição.
_BOILERPLATE_RE = re.compile(
    r"appeared first on|apareceu primeiro (?:em|no)\b"
    r"|\b(?:canal|grupo|comunidade)\b.{0,60}\b(?:whatsapp|telegram)\b"
    r"|\bfontes (?:favoritas|preferidas)\b.{0,25}\bgoogle\b"
    r"|\bassine (?:a|nossa|o)\b.{0,30}\bnewsletter\b|\bsign up for\b|\bsubscribe to\b"
    r"|— ?(?:foto|imagem|crédito|crédito da foto): "
    r"|^nature, published online:|discover the cosmos!|each day a different image or photograph of our",
    re.IGNORECASE,
)
# Bloco curto que só convida a clicar em outra coisa.
_CALL_TO_ACTION_RE = re.compile(
    r"^(?:leia|veja|confira|clique|siga|assista|saiba|ouça|inscreva|receba|baixe|participe|relembre|"
    r"compartilhe|adicione|acompanhe|entenda|mais (?:do|da|de|sobre)|tudo sobre|read (?:more|the)|"
    r"watch|listen|click|related)\b",
    re.IGNORECASE,
)
# "(Confira abaixo o serviço dos jogos)", "Veja acima.", "Veja abaixo:" no meio do parágrafo.
_POINTER_RE = re.compile(
    r"\s*\((?:leia|veja|confira|assista)[^)]{0,140}\)"
    r"|(?<=[.!?])\s+(?:leia|veja|confira|assista)(?: \S+){0,6} (?:acima|abaixo|aqui)\b[^.!?:]{0,60}[.!?:]",
    re.IGNORECASE,
)
_CREDIT_RE = re.compile(
    r"^(?:foto|imagem|crédito|divulgação|reprodução|arquivo|getty|afp|reuters|ap photo|agif)\b|\S ?/ ?\S",
    re.IGNORECASE,
)
# "SÃO PAULO, 23 Dez (Reuters) - "
_DATELINE_RE = re.compile(r"^[A-ZÀ-Ú][A-ZÀ-Ú /.]{2,40}, \d{1,2} \w{3,9}\.? \((?:Reuters|AP|AFP)\)\s*[-–—:]\s*")
# "Matéria atualizada O presidente..." e "Por: Fulana e Beltrana* Em boa parte..."
_LEAD_IN_RE = re.compile(r"^(?:Matéria atualizada(?: às [\dh:]+)?[.:]?\s+(?=[A-ZÀ-Ú])|Explanation:\s*|Por:? [A-ZÀ-Ú][^*.]{3,90}\*\s*)")
# "jogos-testes.Os dois clubes": parágrafos colados na origem.
_GLUED_RE = re.compile(r"(?<=[a-zà-ú]{3}[.!?])(?=[A-ZÀ-Ú][a-zà-ú])")


def _split_blocks(raw: str) -> list[str]:
    """Quebra o HTML (ou texto puro) em blocos, marcando o que é texto de link."""
    if not re.search(r"<\w", raw) and re.search(r"&lt;\w", raw):
        raw = unescape(raw)
    soup = BeautifulSoup(raw, "html.parser")
    for tag in soup(_DROP_TAGS):
        tag.decompose()
    # Em HTML com parágrafos, quebra de linha é só formatação; no texto puro, separa blocos.
    if soup.find("p"):
        for node in soup.find_all(string=re.compile(r"\n")):
            node.replace_with(re.sub(r"\s*\n\s*", " ", node))
    for link in soup.find_all("a"):
        link.insert_before(_LINK_START)
        link.insert_after(_LINK_END)
    for tag in soup.find_all(_BLOCK_TAGS):
        tag.insert_before("\n")
        tag.insert_after("\n")
    text = _INVISIBLE_RE.sub("", unescape(soup.get_text()))
    return [re.sub(r"\s+", " ", line).strip() for line in text.split("\n")]


def _is_only_link(block: str) -> bool:
    outside = re.sub(f"{_LINK_START}.*?{_LINK_END}", "", block)
    return _LINK_START in block and len(re.sub(r"\W", "", outside)) < 12


def ends_sentence(text: str) -> bool:
    return bool(_SENTENCE_END_RE.search(text.strip()))


def is_truncated(text: Optional[str]) -> bool:
    return bool(text and _TRUNCATED_RE.search(text.strip()))


def same_text(a: Optional[str], b: Optional[str]) -> bool:
    """Compara ignorando caixa, espaços e pontuação."""
    left, right = (re.sub(r"\W+", " ", (t or "").lower()).strip() for t in (a, b))
    return bool(left) and left == right


def _drop_cut_sentence(text: str) -> str:
    """Tira a frase que o feed cortou no meio; sem nenhuma frase inteira, assume o corte com "…"."""
    body = _TRUNCATED_RE.sub("", text).strip()
    if ends_sentence(body):
        return body
    whole = re.match(r".*[.!?][\"”’')\]]*(?=\s+[\"“‘'(]?[A-ZÀ-Ú0-9])", body, re.DOTALL)
    if whole and len(whole.group(0)) >= 60:
        return whole.group(0).strip()
    return body.rstrip(" ,;:-") + "…"


def clean_blocks(raw: Optional[str], title: str = "") -> list[str]:
    """Devolve só os parágrafos de notícia, na ordem, cada um terminando em frase completa.

    Se nada no texto parecer parágrafo (linha fina sem ponto final), devolve a primeira linha útil.
    """
    if not raw or not raw.strip():
        return []

    lines: list[str] = []
    for block in _split_blocks(raw):
        if not block or _is_only_link(block):
            continue
        plain = re.sub(r"\s+", " ", block.replace(_LINK_START, "").replace(_LINK_END, "")).strip()
        lines.append(re.sub(r"\s+([,.;:!?)])", r"\1", plain))

    prose: list[str] = []
    fallback: list[str] = []
    for index, line in enumerate(lines):
        if line.startswith(("+", "✅", "🔍", "📲", "📱", "🎧", "▶", "👉")) or _BOILERPLATE_RE.search(line):
            continue
        line = _DATELINE_RE.sub("", re.sub(r"^[^\w\"“‘'(\[$€£#@¿¡]+", "", line))
        if len(line) < 160 and _CALL_TO_ACTION_RE.match(line):
            continue
        if same_text(line, title):
            continue
        following = lines[index + 1] if index + 1 < len(lines) else ""
        has_credit_below = (
            0 < len(following) <= 80 and not ends_sentence(following) and _CREDIT_RE.search(following)
        )
        if has_credit_below and len(line) < 220:
            continue
        line = _GLUED_RE.sub(" ", _LEAD_IN_RE.sub("", _POINTER_RE.sub("", line).strip()))
        if is_truncated(line):
            line = _drop_cut_sentence(line)
            (prose if ends_sentence(line) else fallback).append(line)
        elif ends_sentence(line) and len(line) >= 40:
            prose.append(line)
        elif len(line) >= 40 and not line.endswith(":"):
            fallback.append(line)

    if prose:
        return prose
    if fallback:
        first = fallback[0]
        return [first if is_truncated(first) else first.rstrip(" ,;:-") + "."]
    return []


def excerpt_of(summary: str, blocks: list[str]) -> bool:
    """O resumo é só um trecho que já está no texto completo?"""
    probe = re.sub(r"\W+", " ", summary.lower()).strip()[:60]
    return len(probe) >= 30 and probe in re.sub(r"\W+", " ", " ".join(blocks).lower())


def join_blocks(blocks: list[str], max_chars: int, separator: str = " ") -> Optional[str]:
    """Junta blocos inteiros até o limite (sempre leva ao menos o primeiro)."""
    kept: list[str] = []
    size = 0
    for block in blocks:
        if kept and size + len(block) > max_chars:
            break
        kept.append(block)
        size += len(block) + len(separator)
    return separator.join(kept) or None
