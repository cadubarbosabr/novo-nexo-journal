"""Testes do envio local da edição HTML por SMTP."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from radar.publishers.email_sender import (
    EmailConfigError,
    SMTPConfig,
    build_edition_email,
    find_latest_edition_html,
    send_edition_email,
)


def test_build_edition_email_attaches_html_and_short_body(tmp_path: Path) -> None:
    html_file = tmp_path / "NOVO_NEXO_2026-12-18.html"
    html_content = "<!DOCTYPE html><html lang='pt-BR'><body><h1>NOVO NEXO</h1></body></html>"
    html_file.write_text(html_content, encoding="utf-8")

    msg = build_edition_email(
        html_path=html_file,
        email_from="contato@cadubarbosa.com.br",
        email_to="sicwnb@gmail.com",
    )

    assert "contato@cadubarbosa.com.br" in msg["From"]
    assert msg["To"] == "sicwnb@gmail.com"
    assert msg["Subject"] == "NOVO NEXO | Edição de 18/12/2026"

    body = msg.get_body(preferencelist=("plain",))
    assert body is not None
    assert "18/12/2026" in body.get_content()

    attachments = list(msg.iter_attachments())
    assert len(attachments) == 1
    assert attachments[0].get_filename() == "NOVO_NEXO_2026-12-18.html"
    assert attachments[0].get_content_type() == "text/html"
    assert "NOVO NEXO" in attachments[0].get_content()


def test_find_latest_edition_html_ignores_demo_files(tmp_path: Path) -> None:
    (tmp_path / "NOVO_NEXO_2026-12-17.html").write_text("<html>17</html>", encoding="utf-8")
    (tmp_path / "NOVO_NEXO_2026-12-18.html").write_text("<html>18</html>", encoding="utf-8")
    (tmp_path / "NOVO_NEXO_2026-12-19_DEMO.html").write_text("<html>demo</html>", encoding="utf-8")

    latest = find_latest_edition_html(tmp_path)
    assert latest is not None
    assert latest.name == "NOVO_NEXO_2026-12-18.html"


def test_smtp_config_requires_host_and_password(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SMTP_HOST", raising=False)
    monkeypatch.delenv("SMTP_PASSWORD", raising=False)

    with pytest.raises(EmailConfigError) as exc_info:
        SMTPConfig.from_env()
    assert "SMTP_HOST" in str(exc_info.value)
    assert "SMTP_PASSWORD" in str(exc_info.value)


def test_send_edition_email_starttls_uses_login_and_send(tmp_path: Path) -> None:
    html_file = tmp_path / "NOVO_NEXO_2026-12-18.html"
    html_file.write_text("<!DOCTYPE html><html><body>ok</body></html>", encoding="utf-8")
    cfg = SMTPConfig(
        host="smtp.exemplo.com.br",
        port=587,
        security="starttls",
        user="contato@cadubarbosa.com.br",
        password="secret-password",
        email_from="contato@cadubarbosa.com.br",
        email_from_name="Novo Nexo",
        email_to="sicwnb@gmail.com",
    )

    mock_server = MagicMock()
    with patch("smtplib.SMTP") as mock_smtp_cls:
        mock_smtp_cls.return_value.__enter__.return_value = mock_server
        msg = send_edition_email(html_file, cfg, dry_run=False)

    assert msg["To"] == "sicwnb@gmail.com"
    mock_server.starttls.assert_called_once()
    mock_server.login.assert_called_once_with("contato@cadubarbosa.com.br", "secret-password")
    mock_server.send_message.assert_called_once()
