"""Orquestração do pipeline de ponta a ponta do Radar Útil (modo online e demonstração)."""

from __future__ import annotations

import json
import logging
import re
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from radar.collectors.article_extractor import ArticleExtractor
from radar.config import AppConfig, setup_logging
from radar.database import RadarDatabase
from radar.engines.curation_engine import CurationEngine
from radar.engines.duplicate_detector import DuplicateDetector
from radar.engines.editorial_engine import EditorialEngine
from radar.engines.intelligence_engine import IntelligenceEngine
from radar.engines.political_filter import PoliticalFilter
from radar.engines.research_engine import ResearchEngine
from radar.engines.source_validator import SourceValidator
from radar.models import (
    Article,
    Edition,
    EditionType,
    ExecutionSummary,
    PoliticalStatus,
    SourceAuditEntry,
    SourceQuality,
)
from radar.publishers.html_generator import HTMLGenerator
from radar.publishers.pdf_generator import PDFGenerator
from radar.text_cleanup import is_truncated, same_text


PERIOD_RE = re.compile(r"^(\d+)([hd])$", re.IGNORECASE)


def parse_period(period_str: str) -> timedelta:
    match = PERIOD_RE.match(period_str.strip())
    if not match:
        raise ValueError(
            f"Período inválido: '{period_str}'. Use formatos como 24h, 7d, 15d ou 30d."
        )
    amount = int(match.group(1))
    unit = match.group(2).lower()
    if amount <= 0:
        raise ValueError("O período deve ser maior que zero.")
    return timedelta(hours=amount) if unit == "h" else timedelta(days=amount)


def build_demo_articles(now: datetime) -> list[Article]:
    """Cria registros claramente marcados como demonstração (nunca apresentados como notícias reais)."""
    return [
        Article(
            id="demo_tech_001",
            title="[DEMO] Arquitetura de aceleradores de IA reduz consumo energético em data centers",
            url="https://example.org/demo/aceleradores-ia-eficiencia",
            source_name="Fonte Demonstrativa Tecnologia",
            source_domain="example.org",
            author="Redação de Demonstração",
            published_at=now - timedelta(hours=3),
            language="pt-BR",
            summary_original=(
                "Registro demonstrativo: testes de laboratório em chips de inferência indicam "
                "redução de 28% no consumo elétrico por operação em cargas de trabalho de LLMs."
            ),
            content_text=(
                "Registro demonstrativo para validação do Radar Útil. Este texto ilustra como "
                "notícias técnicas de semicondutores e infraestrutura computacional aparecem na "
                "editoria de Tecnologia e inteligência artificial."
            ),
            category="technology",
            source_quality=SourceQuality.LEVEL_A,
            origin_collector="demo",
            is_demo=True,
        ),
        Article(
            id="demo_science_001",
            title="[DEMO] Novo catalisador aumenta durabilidade de membranas em células de hidrogênio",
            url="https://example.org/demo/catalisador-hidrogenio-estudo",
            source_name="Fonte Demonstrativa Ciência",
            source_domain="example.org",
            author="Laboratório Demonstrativo",
            published_at=now - timedelta(hours=5),
            language="pt-BR",
            summary_original=(
                "Registro demonstrativo: estudo revisado por pares descreve liga metálica que "
                "amplia a vida útil operacional de eletrolisadores industriais em 40%."
            ),
            content_text=(
                "Registro demonstrativo para o Radar de Descobertas e Ciência e pesquisa. "
                "Ilustra a apresentação de estudos científicos e novos materiais sem misturar "
                "com resultados reais."
            ),
            category="science",
            source_quality=SourceQuality.LEVEL_A,
            origin_collector="demo",
            is_demo=True,
        ),
        Article(
            id="demo_energy_001",
            title="[DEMO] Expansão de armazenamento em baterias reduz cortes de geração solar e eólica",
            url="https://example.org/demo/armazenamento-baterias-rede",
            source_name="Fonte Demonstrativa Energia",
            source_domain="example.org",
            author="Equipe Demonstrativa",
            published_at=now - timedelta(hours=6),
            language="pt-BR",
            summary_original=(
                "Registro demonstrativo: novos sistemas de baterias de longa duração conectados "
                "à transmissão aumentam a estabilidade da rede elétrica em horários de pico."
            ),
            content_text=(
                "Registro demonstrativo na editoria de Energia e recursos, ilustrando a cobertura "
                "técnica sobre eletricidade, transmissão e armazenamento energético."
            ),
            category="energy",
            source_quality=SourceQuality.LEVEL_B,
            origin_collector="demo",
            is_demo=True,
        ),
        Article(
            id="demo_markets_001",
            title="[DEMO] Indústria de logística automatizada registra alta de 14% em investimentos de galpões",
            url="https://example.org/demo/logistica-automatizada-balanco",
            source_name="Fonte Demonstrativa Mercados",
            source_domain="example.org",
            author="Análise Demonstrativa",
            published_at=now - timedelta(hours=8),
            language="pt-BR",
            summary_original=(
                "Registro demonstrativo: balanços trimestrais do setor logístico apontam ganho "
                "de produtividade com sistemas de separação robotizada."
            ),
            content_text=(
                "Registro demonstrativo de Mercados e negócios, demonstrando cobertura objetiva "
                "de balanços, logística e indicadores operacionais."
            ),
            category="markets",
            source_quality=SourceQuality.LEVEL_B,
            origin_collector="demo",
            is_demo=True,
        ),
        Article(
            id="demo_health_001",
            title="[DEMO] Ensaio clínico de fase 2 valida biomarcador sanguíneo para diagnóstico precoce",
            url="https://example.org/demo/ensaio-clinico-biomarcador",
            source_name="Fonte Demonstrativa Saúde",
            source_domain="example.org",
            author="Instituto Demonstrativo",
            published_at=now - timedelta(hours=10),
            language="pt-BR",
            summary_original=(
                "Registro demonstrativo: protocolo clínico com 620 participantes alcançou "
                "sensibilidade de 91% na detecção precoce de marcadores inflamatórios."
            ),
            content_text=(
                "Registro demonstrativo para Saúde e biotecnologia, apresentando pesquisa clínica "
                "com dados objetivos."
            ),
            category="health",
            source_quality=SourceQuality.LEVEL_A,
            origin_collector="demo",
            is_demo=True,
        ),
        # Item político proposital para demonstrar que o filtro político bloqueia na execução demo
        Article(
            id="demo_political_blocked",
            title="[DEMO] Candidatos disputam votos em campanha eleitoral no congresso",
            url="https://example.org/demo/item-politico-bloqueado",
            source_name="Fonte Demonstrativa",
            source_domain="example.org",
            published_at=now - timedelta(hours=2),
            language="pt-BR",
            summary_original="Registro demonstrativo de teste do filtro político: deve ser rejeitado.",
            category="other",
            source_quality=SourceQuality.LEVEL_B,
            origin_collector="demo",
            is_demo=True,
        ),
    ]


class RadarWorkflow:
    """Executa o fluxo completo do Radar Útil com logs, auditoria e persistência."""

    def __init__(self, config: AppConfig) -> None:
        self.config = config

    def run_online(
        self,
        period: str = "24h",
        category_slugs: Optional[list[str]] = None,
        generate_pdf: bool = False,
    ) -> tuple[Edition, ExecutionSummary, Path]:
        delta = parse_period(period)
        period_end = datetime.now(timezone.utc)
        period_start = period_end - delta
        edition_id = f"ed_{period_end.strftime('%Y%m%d_%H%M%S')}"

        logger, log_file = setup_logging(self.config, run_id=edition_id)
        logger.info("Iniciando execução online do Novo Nexo (ID=%s, período=%s)", edition_id, period)

        timings: dict[str, float] = {}
        t0 = time.perf_counter()

        research_engine = ResearchEngine(self.config, logger=logger)
        articles, audits = research_engine.collect_all(
            period_start=period_start,
            period_end=period_end,
            category_slugs=category_slugs,
        )
        timings["coleta"] = round(time.perf_counter() - t0, 2)

        return self._finalize_pipeline(
            edition_id=edition_id,
            articles=articles,
            audits=audits,
            period_start=period_start,
            period_end=period_end,
            edition_type=EditionType.REAL,
            generate_pdf=generate_pdf,
            timings=timings,
            logger=logger,
            log_file=log_file,
        )

    def run_demo(
        self,
        generate_pdf: bool = False,
    ) -> tuple[Edition, ExecutionSummary, Path]:
        period_end = datetime.now(timezone.utc)
        period_start = period_end - timedelta(hours=24)
        edition_id = f"demo_{period_end.strftime('%Y%m%d_%H%M%S')}"

        logger, log_file = setup_logging(self.config, run_id=edition_id)
        logger.info("Iniciando EDIÇÃO DE DEMONSTRAÇÃO do Novo Nexo (ID=%s)", edition_id)

        timings: dict[str, float] = {}
        t0 = time.perf_counter()
        articles = build_demo_articles(period_end)
        audits = [
            SourceAuditEntry(
                source_name="Conjunto de Demonstração Local",
                source_type="demo",
                url_or_query="dados locais de demonstração (nenhuma busca externa executada)",
                status="DEMO",
                items_collected=len(articles),
            )
        ]
        timings["coleta_demo"] = round(time.perf_counter() - t0, 2)

        return self._finalize_pipeline(
            edition_id=edition_id,
            articles=articles,
            audits=audits,
            period_start=period_start,
            period_end=period_end,
            edition_type=EditionType.DEMO,
            generate_pdf=generate_pdf,
            timings=timings,
            logger=logger,
            log_file=log_file,
        )

    def _finalize_pipeline(
        self,
        edition_id: str,
        articles: list[Article],
        audits: list[SourceAuditEntry],
        period_start: datetime,
        period_end: datetime,
        edition_type: EditionType,
        generate_pdf: bool,
        timings: dict[str, float],
        logger: logging.Logger,
        log_file: Path,
    ) -> tuple[Edition, ExecutionSummary, Path]:
        net_cfg = self.config.settings.get("network", {})
        cur_cfg = self.config.settings.get("curation", {})
        weights_cfg = self.config.settings.get("scoring_weights", {})
        openai_cfg = self.config.settings.get("openai", {})
        pub_cfg = self.config.settings.get("publication", {})

        # 1. Filtro político (determinístico + semântico se OpenAI configurada)
        t1 = time.perf_counter()
        political_filter = PoliticalFilter(
            filter_config=self.config.political_filter,
            openai_api_key=self.config.openai_api_key if edition_type == EditionType.REAL else None,
            openai_model=self.config.openai_model if edition_type == EditionType.REAL else None,
            timeout_seconds=float(openai_cfg.get("timeout_seconds", 30)),
            logger=logger,
        )
        political_filter.apply(
            articles,
            max_semantic=int(openai_cfg.get("max_articles_for_semantic_filter", 40)),
        )
        timings["filtro_politico"] = round(time.perf_counter() - t1, 2)

        # 2. Validação de fontes, datas e URLs
        t2 = time.perf_counter()
        validator = SourceValidator(
            validate_http=bool(net_cfg.get("validate_links_http", True)) and edition_type == EditionType.REAL,
            timeout_seconds=min(8.0, float(net_cfg.get("request_timeout_seconds", 15))),
            exclude_undated=bool(cur_cfg.get("exclude_undated_items", False)),
            source_windows={s.name: s.window_hours for s in self.config.sources if s.window_hours},
            user_agent=str(self.config.settings.get("app", {}).get("user_agent", "RadarUtilBot/1.0")),
            logger=logger,
        )
        validator.validate(articles, period_start=period_start, period_end=period_end)
        timings["validacao"] = round(time.perf_counter() - t2, 2)

        # 3. Detecção de duplicidades
        t3 = time.perf_counter()
        dedup = DuplicateDetector(
            title_similarity_threshold=float(cur_cfg.get("title_similarity_threshold", 0.78)),
            content_similarity_threshold=float(cur_cfg.get("content_similarity_threshold", 0.72)),
        )
        representatives, group_map, duplicates_count = dedup.deduplicate(articles)
        timings["deduplicacao"] = round(time.perf_counter() - t3, 2)

        # 3b. Anti-repetição entre edições (nunca republica matéria já saída em edição anterior)
        if edition_type == EditionType.REAL:
            representatives, skipped_hist = self._filter_already_published(
                representatives=representatives,
                current_date_str=period_end.strftime("%Y-%m-%d"),
                logger=logger,
            )
            duplicates_count += skipped_hist

        # 4. Score editorial
        t4 = time.perf_counter()
        curation = CurationEngine(
            weights=weights_cfg,
            min_publish_score=float(cur_cfg.get("min_publish_score", 65)),
            review_min_score=float(cur_cfg.get("review_min_score", 50)),
        )
        approved_for_pub = curation.score_articles(
            representatives=representatives,
            group_map=group_map,
            reference_time=period_end,
        )
        timings["score_editorial"] = round(time.perf_counter() - t4, 2)

        # 4b. Texto da página para as escolhidas que chegaram curtas; sem texto, não publica
        if edition_type == EditionType.REAL:
            t4b = time.perf_counter()
            approved_for_pub = self._complete_short_texts(approved_for_pub, political_filter, logger)
            timings["texto_completo"] = round(time.perf_counter() - t4b, 2)

        # 5. Inteligência editorial + montagem da edição
        t5 = time.perf_counter()
        intelligence = IntelligenceEngine(
            openai_api_key=self.config.openai_api_key if edition_type == EditionType.REAL else None,
            openai_model=self.config.openai_model if edition_type == EditionType.REAL else None,
            timeout_seconds=float(openai_cfg.get("timeout_seconds", 30)),
            temperature=float(openai_cfg.get("temperature", 0.2)),
            logger=logger,
        )
        editorial = EditorialEngine(
            config=self.config,
            intelligence_engine=intelligence,
            logger=logger,
        )
        edition = editorial.assemble_edition(
            edition_id=edition_id,
            approved_articles=approved_for_pub,
            group_map=group_map,
            source_audit=audits,
            period_start=period_start,
            period_end=period_end,
            edition_type=edition_type,
        )
        timings["edicao"] = round(time.perf_counter() - t5, 2)

        # 6. Publicação HTML e PDF opcional
        t6 = time.perf_counter()
        html_gen = HTMLGenerator(layout=str(pub_cfg.get("layout", "atlas")))
        html_path = html_gen.generate(
            edition=edition,
            categories=self.config.categories,
            output_dir=self.config.output_path,
            file_prefix=str(pub_cfg.get("file_prefix", "NOVO_NEXO")),
        )
        edition.html_path = str(html_path)

        pdf_path: Optional[Path] = None
        if generate_pdf:
            pdf_gen = PDFGenerator(logger=logger)
            pdf_path = pdf_gen.generate_from_html(
                html_path=html_path,
                page_format=str(pub_cfg.get("pdf_format", "A4")),
            )
            if pdf_path is not None:
                edition.pdf_path = str(pdf_path)
        timings["publicacao"] = round(time.perf_counter() - t6, 2)

        # 7. Persistência no banco SQLite e exportação JSON para revisão/redação no Antigravity
        t7 = time.perf_counter()
        db = RadarDatabase(self.config.database_path)
        db.save_edition(edition=edition, articles=articles, audits=audits)
        latest_json = self.config.database_path.parent / "latest_edition.json"
        latest_json.write_text(edition.model_dump_json(indent=2), encoding="utf-8")
        timings["persistencia"] = round(time.perf_counter() - t7, 2)

        # 8. Métricas e status final
        rejected_political = sum(
            1 for a in articles if a.political_status == PoliticalStatus.REJECTED_POLITICAL
        )
        rejected_quality = sum(
            1 for a in articles if a.political_status == PoliticalStatus.REJECTED_LOW_QUALITY
        )
        needs_review = sum(
            1 for a in articles if a.political_status == PoliticalStatus.NEEDS_REVIEW
        )
        failed_sources = sum(1 for a in audits if a.status in ("ERROR", "BLOCKED"))
        status = "SUCESSO"
        if failed_sources > 0 and len(audits) > 0:
            status = "SUCESSO PARCIAL" if len(edition.stories) > 0 or failed_sources < len(audits) else "FALHA"

        summary = ExecutionSummary(
            period_start=period_start,
            period_end=period_end,
            sources_consulted=len(audits),
            results_collected=len(articles),
            rejected_political=rejected_political,
            rejected_quality=rejected_quality,
            needs_review=needs_review,
            duplicates_grouped=duplicates_count,
            stories_approved=len(edition.stories),
            html_path=str(html_path),
            pdf_path=str(pdf_path) if pdf_path else None,
            database_path=str(self.config.database_path),
            status=status,
            timings_seconds=timings,
        )

        logger.info(
            "Execução concluída (%s): %d coletados, %d políticos rejeitados, %d qualidade, %d duplicados, %d aprovados. HTML=%s",
            status,
            summary.results_collected,
            summary.rejected_political,
            summary.rejected_quality,
            summary.duplicates_grouped,
            summary.stories_approved,
            html_path,
        )
        return edition, summary, log_file

    def _complete_short_texts(
        self,
        approved: list[Article],
        political_filter: PoliticalFilter,
        logger: logging.Logger,
    ) -> list[Article]:
        """Busca na página o texto das finalistas curtas e retira as que seguem sem texto."""
        net = self.config.settings.get("network", {})
        cur = self.config.settings.get("curation", {})
        short = int(cur.get("short_text_chars", 280))
        minimum = int(cur.get("min_story_chars", 80))
        per_category = int(cur.get("max_stories_per_category", 8)) + 4
        feed_only = {s.name for s in self.config.sources if not s.fetch_article}

        def feed_text(article: Article) -> str:
            parts = (article.summary_original, article.content_text)
            return " ".join(p for p in parts if p and not same_text(p, article.title))

        finalists: list[Article] = []
        seen: dict[str, int] = {}
        for article in approved:  # já em ordem de nota
            seen[article.category] = seen.get(article.category, 0) + 1
            text = feed_text(article)
            if (
                seen[article.category] <= per_category
                and article.source_name not in feed_only
                and not article.content_text
                and (len(text) < short or is_truncated(text))
            ):
                finalists.append(article)

        if finalists and net.get("extract_article_content", True):
            extractor = ArticleExtractor(
                timeout_seconds=float(net.get("request_timeout_seconds", 12)),
                max_response_bytes=int(net.get("max_response_bytes", 2_097_152)),
                respect_robots_txt=bool(net.get("respect_robots_txt", True)),
                user_agent=str(self.config.settings.get("app", {}).get("user_agent", "RadarUtilBot/1.0")),
                logger=logger,
            )
            extractor.enrich(finalists, max_to_fetch=int(cur.get("max_article_pages", 40)))

        finalist_ids = {article.id for article in finalists}
        kept: list[Article] = []
        for article in approved:
            if article.id in finalist_ids and article.content_text:
                # O texto novo ainda não passou pelo filtro político.
                status, reason = political_filter.evaluate_deterministic(article)
                if status != PoliticalStatus.APPROVED:
                    article.political_status = status
                    article.verification_notes.append(f"Após ler a página: {reason}")
                    continue
            if len(feed_text(article)) < minimum:
                article.political_status = PoliticalStatus.REJECTED_LOW_QUALITY
                article.verification_notes.append("A fonte não oferece texto além do título.")
                continue
            kept.append(article)
        logger.info(
            "Texto da página: %d finalistas curtas consultadas, %d matérias retiradas.",
            len(finalists),
            len(approved) - len(kept),
        )
        return kept

    def _filter_already_published(
        self,
        representatives: list[Article],
        current_date_str: str,
        logger: logging.Logger,
    ) -> tuple[list[Article], int]:
        """Remove qualquer artigo já publicado em edições anteriores em `editions/**/*.json`."""
        editions_dir = Path(self.config.project_root) / "editions"
        if not editions_dir.exists():
            return representatives, 0

        def _norm_title(text: str) -> str:
            return re.sub(r"\W+", " ", (text or "").lower()).strip()

        def _norm_url(url: str) -> str:
            return (url or "").strip().rstrip("/").lower()

        seen_urls: set[str] = set()
        seen_titles: set[str] = set()
        for path in sorted(editions_dir.rglob("*.json")):
            if path.name.lower() == "index.json" or path.stem >= current_date_str:
                continue
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                for story in data.get("stories") or []:
                    hl = _norm_title(str(story.get("headline") or ""))
                    if hl:
                        seen_titles.add(hl)
                    for src in story.get("sources") or []:
                        u = _norm_url(str(src.get("url") or ""))
                        if u:
                            seen_urls.add(u)
            except Exception as exc:
                logger.debug("Ignorando edição '%s' no histórico anti-repetição: %s", path.name, exc)

        if not seen_urls and not seen_titles:
            return representatives, 0

        kept: list[Article] = []
        skipped = 0
        for art in representatives:
            art_url = _norm_url(art.url)
            art_title = _norm_title(art.title)
            if (art_url and art_url in seen_urls) or (art_title and art_title in seen_titles):
                art.political_status = PoliticalStatus.REJECTED_DUPLICATE
                skipped += 1
            else:
                kept.append(art)

        if skipped:
            logger.info("Anti-repetição histórica: %d matéria(s) já publicada(s) ignorada(s).", skipped)
        return kept, skipped


def format_execution_report(summary: ExecutionSummary, tz_name: str, pdf_requested: bool) -> str:
    from zoneinfo import ZoneInfo

    try:
        tz = ZoneInfo(tz_name)
    except Exception:
        tz = ZoneInfo("UTC")

    start_str = summary.period_start.astimezone(tz).strftime("%d/%m/%Y %H:%M")
    end_str = summary.period_end.astimezone(tz).strftime("%d/%m/%Y %H:%M")
    if summary.pdf_path:
        pdf_line = summary.pdf_path
    elif pdf_requested:
        pdf_line = "não gerado (Playwright ou navegador indisponível)"
    else:
        pdf_line = "não solicitado"

    lines = [
        "",
        "NOVO NEXO | RELATÓRIO DE EXECUÇÃO",
        "",
        f"Período: {start_str} até {end_str} ({tz_name})",
        f"Fontes consultadas: {summary.sources_consulted}",
        f"Resultados coletados: {summary.results_collected}",
        f"Rejeitados pelo filtro político: {summary.rejected_political}",
        f"Rejeitados por qualidade: {summary.rejected_quality}",
        f"Em revisão (não publicados): {summary.needs_review}",
        f"Duplicidades agrupadas: {summary.duplicates_grouped}",
        f"Matérias aprovadas: {summary.stories_approved}",
        "",
        f"HTML: {summary.html_path}",
        f"PDF: {pdf_line}",
        f"Banco: {summary.database_path}",
        f"Status: {summary.status}",
    ]
    return "\n".join(lines)
