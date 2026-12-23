"""Testes do texto das matérias: divisão em frases, tradução e segunda checagem política."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import pytest

from radar.config import load_config
from radar.engines.editorial_engine import EditorialEngine
from radar.engines.intelligence_engine import IntelligenceEngine, _sentence_ends, _truncate_at_sentence
from radar.models import Article, PoliticalStatus, SourceQuality

NASA_TEXT = (
    "Editor's note: This advisory was updated Dec. 22, 2026, to reflect the latest coverage "
    "and start times for U.S. spacewalk 102. NASA will provide coverage of a series of "
    "spacewalks outside the International Space Station."
)


def _first_sentence(text: str) -> str:
    return text[: next(_sentence_ends(text), len(text))]


@pytest.mark.parametrize(
    "text, first",
    [
        ("Atualizado em Dec. 22, 2026. Fim.", "Atualizado em Dec. 22, 2026."),
        ("O pe. Paulo rezou. Depois saiu.", "O pe. Paulo rezou."),
        ("The U.S. Navy left. It returned.", "The U.S. Navy left."),
        ("Dr. J. Smith falou. Todos ouviram.", "Dr. J. Smith falou."),
        ("Barco some no mar. O resgate segue.", "Barco some no mar."),
        ("Ele disse: “Vamos vencer.” O time ganhou.", "Ele disse: “Vamos vencer.”"),
    ],
)
def test_sentence_end_ignores_abbreviations(text: str, first: str) -> None:
    assert _first_sentence(text) == first


def test_truncate_does_not_stop_at_abbreviation() -> None:
    text = "A" + "a" * 50 + " foi lançada. O voo sai em Dec. 22, 2026, de manhã cedo na Flórida."
    assert _truncate_at_sentence(text, max_chars=84).endswith("foi lançada.")


def test_translates_whole_text_before_splitting() -> None:
    received: list[str] = []

    def fake_translate(text: str) -> str:
        received.append(text)
        return text

    _, subtitle, body, _, _ = IntelligenceEngine._fallback_extractive(
        title="NASA to Cover US Spacewalks",
        summary_original=NASA_TEXT,
        content_text=None,
        source_name="NASA",
        category_name="Ciência",
        translate=fake_translate,
    )
    assert received == ["NASA to Cover US Spacewalks", NASA_TEXT]
    assert "Dec. 22, 2026" in subtitle
    assert body.startswith("NASA will provide")


def _assemble(translation: str) -> tuple[list, Article]:
    config = load_config(Path(__file__).resolve().parent.parent)
    engine = EditorialEngine(config, IntelligenceEngine())
    engine.translator.translate = lambda text, source_lang="auto": translation
    engine._backfill_missing_images = lambda stories: None
    article = Article(
        id="en_1",
        title="Leaders meet in Belem",
        url="https://example.org/news/item",
        source_name="Fonte Teste",
        source_domain="example.org",
        language="en",
        summary_original="Leaders met on Tuesday to talk about a new plan for the coming year.",
        category="technology",
        source_quality=SourceQuality.LEVEL_B,
        political_status=PoliticalStatus.APPROVED,
    )
    now = datetime.now(timezone.utc)
    edition = engine.assemble_edition("ed_teste", [article], {}, [], now, now)
    return edition.stories, article


def test_drops_story_that_turns_out_political_after_translation() -> None:
    stories, article = _assemble("Prefeitos se reúnem em Belém para discutir novo plano.")
    assert stories == []
    assert article.political_status == PoliticalStatus.REJECTED_POLITICAL


def test_keeps_harmless_translated_story() -> None:
    stories, article = _assemble("Engenheiros se reúnem em Belém para discutir novo plano.")
    assert len(stories) == 1
    assert article.political_status == PoliticalStatus.APPROVED
