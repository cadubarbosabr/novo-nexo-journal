@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================================
echo   NOVO NEXO - Geracao Automatica da Edicao (24h)
echo ========================================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo [ERRO] Ambiente virtual .venv nao encontrado em %~dp0
    echo Execute: python -m venv .venv ^&^& .\.venv\Scripts\pip install -r requirements.txt
    pause
    exit /b 1
)

".venv\Scripts\python.exe" main.py generate --period 24h
if errorlevel 1 (
    echo.
    echo [AVISO] A execucao terminou com alertas ou falhas. Verifique o log acima.
    pause
    exit /b 1
)

echo.
echo Abrindo a edicao mais recente no navegador...
for /f "delims=" %%F in ('dir /b /o-d "output\NOVO_NEXO_*.html" 2^>nul') do (
    start "" "output\%%F"
    goto :done
)

:done
echo Concluido!
timeout /t 4 >nul
