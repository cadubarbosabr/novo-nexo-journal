"""Leitura, validação de configurações e inicialização de logs do Radar Útil."""

from __future__ import annotations

import logging
import os
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional
from zoneinfo import ZoneInfo

import yaml
from dotenv import load_dotenv

from radar.models import CategoryConfig, SourceConfig


PROJECT_ROOT = Path(__file__).resolve().parent.parent


class SecretRedactingFilter(logging.Filter):
    """Remove possíveis chaves de API ou segredos de qualquer registro de log."""

    def __init__(self, secrets: list[str]) -> None:
        super().__init__()
        self._secrets = [s for s in secrets if s and len(s) >= 8]
        self._pattern = re.compile(r"(sk-[A-Za-z0-9_\-]{12,}|tvly-[A-Za-z0-9_\-]{12,})")

    def filter(self, record: logging.LogRecord) -> bool:
        message = record.getMessage()
        redacted = message
        for secret in self._secrets:
            if secret in redacted:
                redacted = redacted.replace(secret, "[REDACTED]")
        redacted = self._pattern.sub("[REDACTED]", redacted)
        if redacted != message:
            record.msg = redacted
            record.args = ()
        return True


@dataclass
class PoliticalFilterConfig:
    strict_reject_terms: list[str] = field(default_factory=list)
    strict_reject_patterns: list[str] = field(default_factory=list)
    ambiguous_review_terms: list[str] = field(default_factory=list)
    technical_safe_signals: list[str] = field(default_factory=list)
    blocked_url_sections: list[str] = field(default_factory=list)
    blocked_tags: list[str] = field(default_factory=list)


@dataclass
class AppConfig:
    project_root: Path
    settings: dict[str, Any]
    categories: list[CategoryConfig]
    sources: list[SourceConfig]
    political_filter: PoliticalFilterConfig
    openai_api_key: Optional[str]
    openai_model: Optional[str]
    tavily_api_key: Optional[str]
    local_only: bool
    timezone_name: str
    language: str
    database_path: Path
    output_path: Path
    logs_path: Path
    log_level: str

    @property
    def has_openai(self) -> bool:
        if self.local_only:
            return False
        return bool(self.openai_api_key and self.openai_model)

    @property
    def has_openai_key_only(self) -> bool:
        if self.local_only:
            return False
        return bool(self.openai_api_key)

    @property
    def has_tavily(self) -> bool:
        if self.local_only:
            return False
        return bool(self.tavily_api_key)

    @property
    def tz(self) -> ZoneInfo:
        try:
            return ZoneInfo(self.timezone_name)
        except Exception:
            return ZoneInfo("UTC")

    def category_map(self) -> dict[str, CategoryConfig]:
        return {c.slug: c for c in self.categories}

    def enabled_categories(self, filter_slugs: Optional[list[str]] = None) -> list[CategoryConfig]:
        ordered = sorted([c for c in self.categories if c.enabled], key=lambda c: c.order)
        if not filter_slugs:
            return ordered
        wanted = {s.strip().lower() for s in filter_slugs if s.strip()}
        return [c for c in ordered if c.slug.lower() in wanted]

    def enabled_sources(self, filter_categories: Optional[list[str]] = None) -> list[SourceConfig]:
        enabled = [s for s in self.sources if s.enabled]
        if not filter_categories:
            return enabled
        wanted = {c.strip().lower() for c in filter_categories if c.strip()}
        return [
            s
            for s in enabled
            if not s.categories or any(cat.lower() in wanted for cat in s.categories)
        ]


def _load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Arquivo de configuração ausente: {path}")
    with path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    return data if isinstance(data, dict) else {}


def _resolve_path(root: Path, raw_path: str) -> Path:
    candidate = Path(raw_path)
    if candidate.is_absolute():
        return candidate
    return root / candidate


def load_config(project_root: Optional[Path] = None) -> AppConfig:
    root = project_root or PROJECT_ROOT
    env_file = root / ".env"
    if env_file.exists():
        load_dotenv(env_file, override=False)

    config_dir = root / "config"
    settings = _load_yaml(config_dir / "settings.yaml")
    categories_raw = _load_yaml(config_dir / "categories.yaml")
    sources_raw = _load_yaml(config_dir / "sources.yaml")
    political_raw = _load_yaml(config_dir / "political_filter.yaml")

    categories = [CategoryConfig(**item) for item in categories_raw.get("categories", [])]
    sources = [SourceConfig(**item) for item in sources_raw.get("sources", [])]
    political_filter = PoliticalFilterConfig(
        strict_reject_terms=political_raw.get("strict_reject_terms", []),
        strict_reject_patterns=political_raw.get("strict_reject_patterns", []),
        ambiguous_review_terms=political_raw.get("ambiguous_review_terms", []),
        technical_safe_signals=political_raw.get("technical_safe_signals", []),
        blocked_url_sections=political_raw.get("blocked_url_sections", []),
        blocked_tags=political_raw.get("blocked_tags", []),
    )

    app_settings = settings.get("app", {})
    pub_settings = settings.get("publication", {})

    timezone_name = os.getenv("RADAR_TIMEZONE") or app_settings.get("timezone", "America/Sao_Paulo")
    language = os.getenv("RADAR_LANGUAGE") or app_settings.get("language", "pt-BR")
    db_raw = os.getenv("RADAR_DATABASE_PATH") or "data/novo_nexo.db"
    out_raw = os.getenv("RADAR_OUTPUT_PATH") or pub_settings.get("output_dir", "output")
    log_level = (os.getenv("RADAR_LOG_LEVEL") or "INFO").upper()

    mode_env = (os.getenv("RADAR_MODE") or str(app_settings.get("mode", "local"))).strip().lower()
    use_external_apis = bool(app_settings.get("use_external_apis", False))
    local_only = (mode_env == "local") or (not use_external_apis)

    openai_api_key = None if local_only else ((os.getenv("OPENAI_API_KEY") or "").strip() or None)
    openai_model = None if local_only else ((os.getenv("OPENAI_MODEL") or "").strip() or None)
    tavily_api_key = None if local_only else ((os.getenv("TAVILY_API_KEY") or "").strip() or None)

    return AppConfig(
        project_root=root,
        settings=settings,
        categories=categories,
        sources=sources,
        political_filter=political_filter,
        openai_api_key=openai_api_key,
        openai_model=openai_model,
        tavily_api_key=tavily_api_key,
        local_only=local_only,
        timezone_name=timezone_name,
        language=language,
        database_path=_resolve_path(root, db_raw),
        output_path=_resolve_path(root, out_raw),
        logs_path=root / "logs",
        log_level=log_level,
    )


def setup_logging(config: AppConfig, run_id: Optional[str] = None) -> tuple[logging.Logger, Path]:
    config.logs_path.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    suffix = f"_{run_id}" if run_id else ""
    log_file = config.logs_path / f"radar_util_{stamp}{suffix}.log"

    logger = logging.getLogger("radar_util")
    logger.setLevel(getattr(logging, config.log_level, logging.INFO))
    logger.handlers.clear()
    logger.propagate = False

    secrets = [s for s in [config.openai_api_key, config.tavily_api_key] if s]
    redactor = SecretRedactingFilter(secrets)

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(formatter)
    file_handler.addFilter(redactor)
    logger.addHandler(file_handler)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.addFilter(redactor)
    logger.addHandler(console_handler)

    return logger, log_file
