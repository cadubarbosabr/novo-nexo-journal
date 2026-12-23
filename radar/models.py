"""Modelos de dados Pydantic do Radar Útil."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional
from urllib.parse import urlparse

from pydantic import BaseModel, Field, field_validator


class PoliticalStatus(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED_POLITICAL = "REJECTED_POLITICAL"
    REJECTED_LOW_QUALITY = "REJECTED_LOW_QUALITY"
    REJECTED_DUPLICATE = "REJECTED_DUPLICATE"
    NEEDS_REVIEW = "NEEDS_REVIEW"


class SourceQuality(str, Enum):
    LEVEL_A = "A"
    LEVEL_B = "B"
    LEVEL_C = "C"
    LEVEL_D = "D"


class ConfidenceLevel(str, Enum):
    HIGH = "alta"
    MEDIUM = "média"
    LIMITED = "limitada"


class EditionType(str, Enum):
    REAL = "real"
    DEMO = "demo"


class SourceType(str, Enum):
    RSS = "rss"
    WEB_SEARCH = "web_search"
    OFFICIAL = "official"


def _ensure_utc(dt: Optional[datetime]) -> Optional[datetime]:
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _validate_http_url(url: str) -> str:
    cleaned = url.strip()
    parsed = urlparse(cleaned)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError(f"URL inválida (esperado http/https com domínio): {url!r}")
    return cleaned


class CategoryConfig(BaseModel):
    title_keywords_only: bool = False  # palavra-chave só vale no título (e pesa mais)
    slug: str
    name: str
    order: int = 100
    enabled: bool = True
    keywords: list[str] = Field(default_factory=list)
    search_queries: list[str] = Field(default_factory=list)


class SourceConfig(BaseModel):
    name: str
    url: str
    categories: list[str] = Field(default_factory=list)
    language: str = "en"
    source_type: SourceType = SourceType.RSS
    reliability: SourceQuality = SourceQuality.LEVEL_B
    enabled: bool = True
    pages: int = Field(default=1, ge=1, le=5)  # páginas do feed (?paged=N, WordPress)
    window_hours: Optional[int] = Field(default=None, ge=1)  # janela própria para fonte de baixo volume
    fetch_article: bool = True  # False: usa só o texto do feed, sem abrir a página
    notes: Optional[str] = None

    @field_validator("url")
    @classmethod
    def check_url(cls, value: str) -> str:
        return _validate_http_url(value)


class ScoreBreakdown(BaseModel):
    practical_relevance: float = Field(ge=0.0, le=100.0)
    impact: float = Field(ge=0.0, le=100.0)
    originality: float = Field(ge=0.0, le=100.0)
    reliability: float = Field(ge=0.0, le=100.0)
    recency: float = Field(ge=0.0, le=100.0)
    total: float = Field(ge=0.0, le=100.0)
    rationale: str = ""


class Article(BaseModel):
    id: str
    title: str
    url: str
    source_name: str
    source_domain: str
    author: Optional[str] = None
    published_at: Optional[datetime] = None
    published_date_only: bool = False  # a fonte informou só o dia, sem horário
    event_date: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    collected_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    language: str = "pt-BR"
    summary_original: Optional[str] = None
    content_text: Optional[str] = None
    category: str = "other"
    political_status: PoliticalStatus = PoliticalStatus.PENDING
    source_quality: SourceQuality = SourceQuality.LEVEL_C
    editorial_score: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    score_breakdown: Optional[ScoreBreakdown] = None
    image_url: Optional[str] = None
    tags: list[str] = Field(default_factory=list)
    duplicate_group: Optional[str] = None
    verification_notes: list[str] = Field(default_factory=list)
    origin_query: Optional[str] = None
    origin_collector: str = "rss"
    external_id: Optional[str] = None
    http_status: Optional[int] = None
    is_demo: bool = False

    @field_validator("url")
    @classmethod
    def check_url(cls, value: str) -> str:
        return _validate_http_url(value)

    @field_validator("published_at", "event_date", "updated_at", "collected_at")
    @classmethod
    def normalize_dt(cls, value: Optional[datetime]) -> Optional[datetime]:
        return _ensure_utc(value)


class StorySource(BaseModel):
    name: str
    url: str
    domain: str
    quality: SourceQuality = SourceQuality.LEVEL_B
    published_at: Optional[datetime] = None

    @field_validator("url")
    @classmethod
    def check_url(cls, value: str) -> str:
        return _validate_http_url(value)

    @field_validator("published_at")
    @classmethod
    def normalize_dt(cls, value: Optional[datetime]) -> Optional[datetime]:
        return _ensure_utc(value)


class PublishedStory(BaseModel):
    id: str
    headline: str
    subtitle: str
    body: str
    why_it_matters: str
    category: str
    category_name: str
    published_at: Optional[datetime] = None
    event_date: Optional[datetime] = None
    sources: list[StorySource] = Field(min_length=1)
    confidence_level: ConfidenceLevel = ConfidenceLevel.MEDIUM
    confirmation_limitation: Optional[str] = None
    editorial_score: float = Field(ge=0.0, le=100.0)
    image_url: Optional[str] = None
    ai_synthesized: bool = False
    is_demo: bool = False

    @field_validator("published_at", "event_date")
    @classmethod
    def normalize_dt(cls, value: Optional[datetime]) -> Optional[datetime]:
        return _ensure_utc(value)


class TrendItem(BaseModel):
    title: str
    fact_basis: str
    analysis: str
    practical_implication: str
    related_categories: list[str] = Field(default_factory=list)


class DiscoveryItem(BaseModel):
    title: str
    summary: str
    category_name: str
    source_name: str
    source_url: str

    @field_validator("source_url")
    @classmethod
    def check_url(cls, value: str) -> str:
        return _validate_http_url(value)


class SourceAuditEntry(BaseModel):
    source_name: str
    source_type: str
    url_or_query: str
    status: str
    items_collected: int = 0
    error_message: Optional[str] = None


class ExecutionSummary(BaseModel):
    period_start: datetime
    period_end: datetime
    sources_consulted: int = 0
    results_collected: int = 0
    rejected_political: int = 0
    rejected_quality: int = 0
    needs_review: int = 0
    duplicates_grouped: int = 0
    stories_approved: int = 0
    html_path: Optional[str] = None
    pdf_path: Optional[str] = None
    database_path: str = ""
    status: str = "SUCESSO"
    timings_seconds: dict[str, float] = Field(default_factory=dict)

    @field_validator("period_start", "period_end")
    @classmethod
    def normalize_dt(cls, value: datetime) -> datetime:
        result = _ensure_utc(value)
        assert result is not None
        return result


class MarketQuote(BaseModel):
    slug: str
    label: str
    value: str
    change_pct: float = 0.0
    symbol: str = ""
    change_abs: str = ""
    url: str = ""
    sparkline: list[float] = Field(default_factory=list)


class Edition(BaseModel):
    id: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    period_start: datetime
    period_end: datetime
    timezone: str = "America/Sao_Paulo"
    stories: list[PublishedStory] = Field(default_factory=list)
    headlines: list[PublishedStory] = Field(default_factory=list)
    editorial_summary: str = ""
    trends: list[TrendItem] = Field(default_factory=list)
    discoveries: list[DiscoveryItem] = Field(default_factory=list)
    market_quotes: list[MarketQuote] = Field(default_factory=list)
    source_audit: list[SourceAuditEntry] = Field(default_factory=list)
    html_path: Optional[str] = None
    pdf_path: Optional[str] = None
    edition_type: EditionType = EditionType.REAL
    ai_enabled: bool = False
    metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("created_at", "period_start", "period_end")
    @classmethod
    def normalize_dt(cls, value: datetime) -> datetime:
        result = _ensure_utc(value)
        assert result is not None
        return result
