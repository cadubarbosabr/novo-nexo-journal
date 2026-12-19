"""Persistência local SQLite para o Radar Útil."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from radar.models import Article, Edition, SourceAuditEntry


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS editions (
    id TEXT PRIMARY KEY,
    created_at TEXT NOT NULL,
    period_start TEXT NOT NULL,
    period_end TEXT NOT NULL,
    timezone TEXT NOT NULL,
    edition_type TEXT NOT NULL,
    ai_enabled INTEGER NOT NULL DEFAULT 0,
    editorial_summary TEXT,
    stories_count INTEGER NOT NULL DEFAULT 0,
    html_path TEXT,
    pdf_path TEXT,
    payload_json TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_editions_created_at ON editions(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_editions_type ON editions(edition_type);

CREATE TABLE IF NOT EXISTS articles (
    id TEXT PRIMARY KEY,
    edition_id TEXT,
    title TEXT NOT NULL,
    url TEXT NOT NULL,
    source_name TEXT NOT NULL,
    source_domain TEXT NOT NULL,
    author TEXT,
    published_at TEXT,
    event_date TEXT,
    updated_at TEXT,
    collected_at TEXT NOT NULL,
    language TEXT NOT NULL,
    summary_original TEXT,
    content_text TEXT,
    category TEXT NOT NULL,
    political_status TEXT NOT NULL,
    source_quality TEXT NOT NULL,
    editorial_score REAL,
    score_breakdown_json TEXT,
    duplicate_group TEXT,
    verification_notes_json TEXT,
    origin_query TEXT,
    origin_collector TEXT NOT NULL,
    external_id TEXT,
    http_status INTEGER,
    is_demo INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (edition_id) REFERENCES editions(id)
);

CREATE INDEX IF NOT EXISTS idx_articles_url ON articles(url);
CREATE INDEX IF NOT EXISTS idx_articles_published_at ON articles(published_at);
CREATE INDEX IF NOT EXISTS idx_articles_domain ON articles(source_domain);
CREATE INDEX IF NOT EXISTS idx_articles_category ON articles(category);
CREATE INDEX IF NOT EXISTS idx_articles_edition ON articles(edition_id);
CREATE INDEX IF NOT EXISTS idx_articles_external_id ON articles(external_id);
CREATE INDEX IF NOT EXISTS idx_articles_status ON articles(political_status);

CREATE TABLE IF NOT EXISTS source_audits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    edition_id TEXT NOT NULL,
    executed_at TEXT NOT NULL,
    source_name TEXT NOT NULL,
    source_type TEXT NOT NULL,
    url_or_query TEXT NOT NULL,
    status TEXT NOT NULL,
    items_collected INTEGER NOT NULL DEFAULT 0,
    error_message TEXT,
    FOREIGN KEY (edition_id) REFERENCES editions(id)
);

CREATE INDEX IF NOT EXISTS idx_audits_edition ON source_audits(edition_id);
CREATE INDEX IF NOT EXISTS idx_audits_status ON source_audits(status);
"""


class RadarDatabase:
    """Camada de acesso SQLite do Radar Útil."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(SCHEMA_SQL)

    def save_edition(
        self,
        edition: Edition,
        articles: list[Article],
        audits: list[SourceAuditEntry],
    ) -> None:
        now_iso = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO editions (
                    id, created_at, period_start, period_end, timezone,
                    edition_type, ai_enabled, editorial_summary, stories_count,
                    html_path, pdf_path, payload_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    edition.id,
                    edition.created_at.isoformat(),
                    edition.period_start.isoformat(),
                    edition.period_end.isoformat(),
                    edition.timezone,
                    edition.edition_type.value,
                    1 if edition.ai_enabled else 0,
                    edition.editorial_summary,
                    len(edition.stories),
                    edition.html_path,
                    edition.pdf_path,
                    edition.model_dump_json(),
                ),
            )

            for article in articles:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO articles (
                        id, edition_id, title, url, source_name, source_domain,
                        author, published_at, event_date, updated_at, collected_at,
                        language, summary_original, content_text, category,
                        political_status, source_quality, editorial_score,
                        score_breakdown_json, duplicate_group, verification_notes_json,
                        origin_query, origin_collector, external_id, http_status, is_demo
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        article.id,
                        edition.id,
                        article.title,
                        article.url,
                        article.source_name,
                        article.source_domain,
                        article.author,
                        article.published_at.isoformat() if article.published_at else None,
                        article.event_date.isoformat() if article.event_date else None,
                        article.updated_at.isoformat() if article.updated_at else None,
                        article.collected_at.isoformat(),
                        article.language,
                        article.summary_original,
                        article.content_text,
                        article.category,
                        article.political_status.value,
                        article.source_quality.value,
                        article.editorial_score,
                        article.score_breakdown.model_dump_json() if article.score_breakdown else None,
                        article.duplicate_group,
                        json.dumps(article.verification_notes, ensure_ascii=False),
                        article.origin_query,
                        article.origin_collector,
                        article.external_id,
                        article.http_status,
                        1 if article.is_demo else 0,
                    ),
                )

            for audit in audits:
                conn.execute(
                    """
                    INSERT INTO source_audits (
                        edition_id, executed_at, source_name, source_type,
                        url_or_query, status, items_collected, error_message
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        edition.id,
                        now_iso,
                        audit.source_name,
                        audit.source_type,
                        audit.url_or_query,
                        audit.status,
                        audit.items_collected,
                        audit.error_message,
                    ),
                )

    def list_editions(self, limit: int = 20) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, created_at, period_start, period_end, timezone,
                       edition_type, ai_enabled, stories_count, html_path, pdf_path
                FROM editions
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def get_edition(self, edition_id: str) -> Optional[Edition]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT payload_json FROM editions WHERE id = ?",
                (edition_id,),
            ).fetchone()
        if not row:
            return None
        return Edition.model_validate_json(row["payload_json"])

    def get_edition_stats(self, edition_id: str) -> dict[str, int]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT political_status, COUNT(*) AS total
                FROM articles
                WHERE edition_id = ?
                GROUP BY political_status
                """,
                (edition_id,),
            ).fetchall()
        return {row["political_status"]: int(row["total"]) for row in rows}
