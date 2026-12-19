"""Interface de linha de comando (CLI) do Radar Útil."""

from __future__ import annotations

import argparse
import importlib
import os
import subprocess
import sys
from pathlib import Path
from typing import Optional

from radar import __version__
from radar.config import PROJECT_ROOT, load_config
from radar.database import RadarDatabase
from radar.publishers.pdf_generator import PDFGenerator
from radar.workflow import RadarWorkflow, format_execution_report


REQUIRED_PACKAGES = [
    ("pydantic", "pydantic"),
    ("yaml", "PyYAML"),
    ("jinja2", "Jinja2"),
    ("httpx", "httpx"),
    ("feedparser", "feedparser"),
    ("dotenv", "python-dotenv"),
    ("bs4", "beautifulsoup4"),
    ("pytest", "pytest"),
]

OPTIONAL_PACKAGES = [
    ("openai", "openai (classificação semântica e síntese editorial)"),
    ("playwright", "playwright (exportação PDF opcional)"),
]


def _check_writable(directory: Path) -> tuple[bool, str]:
    try:
        directory.mkdir(parents=True, exist_ok=True)
        probe = directory / ".write_probe"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink(missing_ok=True)
        return True, str(directory)
    except Exception as exc:
        return False, f"{directory} ({exc})"


def cmd_doctor() -> int:
    print(f"NOVO NEXO v{__version__} | DIAGNÓSTICO DO AMBIENTE\n")
    critical_failures = 0

    # 1. Python
    py_ok = sys.version_info >= (3, 12)
    print(
        f"[{'OK' if py_ok else 'ERRO'}] Python: {sys.version.split()[0]} (recomendado >= 3.12)"
    )
    if not py_ok:
        critical_failures += 1

    # 2. Ambiente virtual
    in_venv = sys.prefix != getattr(sys, "base_prefix", sys.prefix)
    if in_venv:
        print(f"[OK] Ambiente virtual ativo: {sys.prefix}")
    else:
        print(
            "[AVISO] Ambiente virtual não está ativo. Recomendado: .\\.venv\\Scripts\\Activate.ps1"
        )

    # 3. Dependências obrigatórias
    print("\nDependências obrigatórias:")
    for module_name, display in REQUIRED_PACKAGES:
        try:
            importlib.import_module(module_name)
            print(f"  [OK] {display}")
        except ImportError:
            print(f"  [ERRO] {display} ausente")
            critical_failures += 1

    # 4. Dependências opcionais
    print("\nDependências opcionais:")
    for module_name, display in OPTIONAL_PACKAGES:
        try:
            importlib.import_module(module_name)
            print(f"  [OK] {display}")
        except ImportError:
            print(f"  [OPCIONAL] {display} não instalado")

    # 5. Arquivos de configuração
    print("\nArquivos de configuração:")
    config_files = [
        PROJECT_ROOT / "config" / "settings.yaml",
        PROJECT_ROOT / "config" / "categories.yaml",
        PROJECT_ROOT / "config" / "sources.yaml",
        PROJECT_ROOT / "config" / "political_filter.yaml",
        PROJECT_ROOT / ".env.example",
    ]
    for cfg_file in config_files:
        exists = cfg_file.exists()
        print(f"  [{'OK' if exists else 'ERRO'}] {cfg_file.relative_to(PROJECT_ROOT)}")
        if not exists:
            critical_failures += 1

    env_file = PROJECT_ROOT / ".env"
    print(
        f"  [{'OK' if env_file.exists() else 'INFO'}] .env "
        f"({'encontrado' if env_file.exists() else 'não criado ainda; copie .env.example para .env'})"
    )

    try:
        config = load_config(PROJECT_ROOT)
        print(
            f"  [OK] Configuração carregada ({len(config.categories)} categorias, "
            f"{len(config.enabled_sources())} fontes ativas de {len(config.sources)} cadastradas)"
        )
    except Exception as exc:
        print(f"  [ERRO] Falha ao carregar configuração: {exc}")
        return 1

    # 6. Permissões de escrita
    print("\nPermissões de escrita:")
    for label, path in [
        ("data", config.database_path.parent),
        ("output", config.output_path),
        ("logs", config.logs_path),
    ]:
        ok, detail = _check_writable(path)
        print(f"  [{'OK' if ok else 'ERRO'}] {label}: {detail}")
        if not ok:
            critical_failures += 1

    # 7. Modo operacional (100% local sem APIs externas por padrão)
    print("\nModo de execução e provedores:")
    if config.local_only:
        print(
            "  [OK] Modo 100% local ativo (sem APIs externas: coleta direta via RSS/Atom + curadoria local)"
        )
    else:
        if config.openai_api_key:
            if config.openai_model:
                print(f"  [OK] OPENAI_API_KEY: configurada | OPENAI_MODEL: {config.openai_model}")
            else:
                print(
                    "  [AVISO] OPENAI_API_KEY: configurada, mas OPENAI_MODEL ausente no .env"
                )
        else:
            print(
                "  [AUSENTE] OPENAI_API_KEY: não configurada (modo factual local)"
            )

        if config.tavily_api_key:
            print("  [OK] TAVILY_API_KEY: configurada")
        else:
            print(
                "  [AUSENTE] TAVILY_API_KEY: não configurada (coleta via RSS)"
            )

    # 8. Playwright
    pw_ok, pw_msg = PDFGenerator.is_available()
    print(f"  [{'OK' if pw_ok else 'OPCIONAL'}] PDF/Playwright: {pw_msg}")

    # 9. Envio por e-mail (SMTP local)
    smtp_host = os.getenv("SMTP_HOST", "").strip()
    smtp_pass = os.getenv("SMTP_PASSWORD", "").strip()
    email_from = os.getenv("EMAIL_FROM", "contato@cadubarbosa.com.br").strip()
    email_to = os.getenv("EMAIL_TO", "sicwnb@gmail.com").strip()
    if smtp_host and smtp_pass:
        print(f"  [OK] SMTP configurado ({smtp_host} | {email_from} -> {email_to})")
    else:
        print(
            f"  [PENDENTE] SMTP: configure SMTP_HOST e SMTP_PASSWORD no .env para enviar "
            f"({email_from} -> {email_to})"
        )

    print("\nResultado do diagnóstico:", "PRONTO PARA USO" if critical_failures == 0 else f"COM {critical_failures} FALHA(S) CRÍTICA(S)")
    return 0 if critical_failures == 0 else 1


def cmd_generate(period: str, categories: Optional[str], pdf: bool) -> int:
    config = load_config(PROJECT_ROOT)
    cat_list = [c.strip() for c in categories.split(",") if c.strip()] if categories else None
    workflow = RadarWorkflow(config)
    _, summary, log_file = workflow.run_online(
        period=period,
        category_slugs=cat_list,
        generate_pdf=pdf,
    )
    print(format_execution_report(summary, config.timezone_name, pdf_requested=pdf))
    print(f"Log: {log_file}")
    return 0 if summary.status != "FALHA" else 1


def cmd_demo(pdf: bool) -> int:
    config = load_config(PROJECT_ROOT)
    workflow = RadarWorkflow(config)
    _, summary, log_file = workflow.run_demo(generate_pdf=pdf)
    print(format_execution_report(summary, config.timezone_name, pdf_requested=pdf))
    print(f"Log: {log_file}")
    return 0


def cmd_history(limit: int) -> int:
    config = load_config(PROJECT_ROOT)
    db = RadarDatabase(config.database_path)
    rows = db.list_editions(limit=limit)
    if not rows:
        print("Nenhuma edição registrada no banco ainda.")
        return 0

    print(f"NOVO NEXO | HISTÓRICO DE EDIÇÕES (últimas {len(rows)})\n")
    for row in rows:
        print(
            f"- {row['id']} | tipo={row['edition_type']} | matérias={row['stories_count']} | "
            f"criada={row['created_at']} | HTML={row['html_path'] or '-'}"
        )
    return 0


def cmd_sources() -> int:
    config = load_config(PROJECT_ROOT)
    print(f"NOVO NEXO | FONTES CONFIGURADAS ({len(config.sources)})\n")
    for src in config.sources:
        state = "ATIVA" if src.enabled else "DESATIVADA"
        cats = ", ".join(src.categories) if src.categories else "geral"
        print(
            f"[{state}] {src.name} | Nível {src.reliability.value} | {src.language} | "
            f"categorias: {cats}\n        {src.url}"
        )
    return 0


def cmd_render(input_path: str, pdf: bool) -> int:
    config = load_config(PROJECT_ROOT)
    src = Path(input_path)
    if not src.is_absolute():
        src = PROJECT_ROOT / src
    if not src.exists():
        print(f"Arquivo JSON não encontrado: {src}")
        return 1

    from radar.models import Edition
    from radar.publishers.html_generator import HTMLGenerator

    edition = Edition.model_validate_json(src.read_text(encoding="utf-8"))
    pub_cfg = config.settings.get("publication", {})
    html_gen = HTMLGenerator(layout=str(pub_cfg.get("layout", "atlas")))
    html_path = html_gen.generate(
        edition=edition,
        categories=config.categories,
        output_dir=config.output_path,
        file_prefix=str(pub_cfg.get("file_prefix", "NOVO_NEXO")),
    )
    edition.html_path = str(html_path)

    pdf_path = None
    if pdf:
        pdf_gen = PDFGenerator()
        pdf_path = pdf_gen.generate_from_html(
            html_path=html_path,
            page_format=str(pub_cfg.get("pdf_format", "A4")),
        )
        if pdf_path is not None:
            edition.pdf_path = str(pdf_path)

    db = RadarDatabase(config.database_path)
    db.save_edition(edition=edition, articles=[], audits=[])
    print(f"HTML renderizado com sucesso: {html_path}")
    if pdf_path:
        print(f"PDF renderizado com sucesso: {pdf_path}")
    return 0


def cmd_send_email(
    file_path: Optional[str],
    email_to: Optional[str],
    email_from: Optional[str],
    dry_run: bool,
) -> int:
    config = load_config(PROJECT_ROOT)
    from radar.publishers.email_sender import (
        EmailConfigError,
        SMTPConfig,
        find_latest_edition_html,
        send_edition_email,
    )

    pub_cfg = config.settings.get("publication", {})
    file_prefix = str(pub_cfg.get("file_prefix", "NOVO_NEXO"))

    if file_path:
        target = Path(file_path)
        if not target.is_absolute():
            target = PROJECT_ROOT / target
    else:
        found = find_latest_edition_html(config.output_path, file_prefix=file_prefix)
        if found is None:
            print(f"Nenhuma edição HTML encontrada em {config.output_path}.")
            return 1
        target = found

    if not target.exists():
        print(f"Arquivo HTML não encontrado: {target}")
        return 1

    try:
        smtp_cfg = SMTPConfig.from_env(from_override=email_from, to_override=email_to)
    except EmailConfigError as exc:
        print(f"Erro de configuração SMTP: {exc}")
        return 1

    try:
        msg = send_edition_email(
            html_path=target,
            smtp_config=smtp_cfg,
            timezone_name=config.timezone_name,
            dry_run=dry_run,
        )
    except Exception as exc:
        print(f"Falha ao enviar e-mail via SMTP ({smtp_cfg.host}:{smtp_cfg.port}): {exc}")
        return 1

    mode_label = "[DRY-RUN] " if dry_run else ""
    print(
        f"{mode_label}E-mail enviado com sucesso: {msg['Subject']} | "
        f"De: {smtp_cfg.email_from} -> Para: {smtp_cfg.email_to} | Anexo: {target.name}"
    )
    return 0


def cmd_test() -> int:
    cmd = [sys.executable, "-m", "pytest", "-v", str(PROJECT_ROOT / "tests")]
    env = os.environ.copy()
    env["PYTHONPATH"] = str(PROJECT_ROOT)
    result = subprocess.run(cmd, cwd=str(PROJECT_ROOT), env=env)
    return result.returncode


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="novo-nexo",
        description="NOVO NEXO: curador automatizado de informações úteis, factuais e sem política.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("doctor", help="Verifica ambiente, dependências, configurações e credenciais.")

    gen = sub.add_parser("generate", help="Executa coleta online e gera uma edição real.")
    gen.add_argument(
        "--period",
        default="24h",
        help="Janela temporal de apuração (ex.: 24h, 7d, 15d, 30d). Padrão: 24h.",
    )
    gen.add_argument(
        "--categories",
        default=None,
        help="Lista de slugs de categorias separadas por vírgula (ex.: technology,science,energy).",
    )
    gen.add_argument(
        "--pdf",
        action="store_true",
        help="Exporta também a edição em PDF via Playwright (se disponível).",
    )

    demo = sub.add_parser(
        "demo",
        help="Gera uma EDIÇÃO DE DEMONSTRAÇÃO com dados locais claramente identificados.",
    )
    demo.add_argument(
        "--pdf",
        action="store_true",
        help="Exporta também a edição demonstrativa em PDF via Playwright (se disponível).",
    )

    hist = sub.add_parser("history", help="Consulta edições anteriores salvas no SQLite.")
    hist.add_argument("--limit", type=int, default=20, help="Quantidade máxima de edições.")

    sub.add_parser("sources", help="Lista todas as fontes configuradas em config/sources.yaml.")
    ren = sub.add_parser(
        "render",
        help="Renderiza HTML (e PDF opcional) a partir de um JSON de edição revisado no Antigravity.",
    )
    ren.add_argument(
        "--input",
        default="data/latest_edition.json",
        help="Caminho do arquivo JSON da edição. Padrão: data/latest_edition.json.",
    )
    ren.add_argument(
        "--pdf",
        action="store_true",
        help="Exporta também em PDF via Playwright (se disponível).",
    )
    mail = sub.add_parser(
        "send-email",
        help="Envia a edição HTML mais recente (ou um arquivo específico) por e-mail via SMTP local.",
    )
    mail.add_argument(
        "--file",
        default=None,
        help="Caminho do arquivo HTML a enviar. Padrão: edição mais recente em output/.",
    )
    mail.add_argument(
        "--to",
        default=None,
        help="E-mail de destino (sobrescreve EMAIL_TO do .env).",
    )
    mail.add_argument(
        "--from",
        dest="email_from",
        default=None,
        help="E-mail remetente (sobrescreve EMAIL_FROM do .env).",
    )
    mail.add_argument(
        "--dry-run",
        action="store_true",
        help="Monta e valida a mensagem/anexo sem disparar conexão SMTP.",
    )
    sub.add_parser("test", help="Executa a suíte de testes automatizados com pytest.")

    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "doctor":
        return cmd_doctor()
    if args.command == "generate":
        return cmd_generate(period=args.period, categories=args.categories, pdf=args.pdf)
    if args.command == "demo":
        return cmd_demo(pdf=args.pdf)
    if args.command == "history":
        return cmd_history(limit=args.limit)
    if args.command == "sources":
        return cmd_sources()
    if args.command == "render":
        return cmd_render(input_path=args.input, pdf=args.pdf)
    if args.command == "send-email":
        return cmd_send_email(
            file_path=args.file,
            email_to=args.to,
            email_from=args.email_from,
            dry_run=args.dry_run,
        )
    if args.command == "test":
        return cmd_test()
    return 1
