# HANDOFF DO PROJETO — NOVO NEXO JOURNAL

Este arquivo foi gerado para facilitar a abertura e continuidade do projeto em qualquer outro modelo ou ambiente de IA (Claude Code, Codex, Cursor, Gemini CLI, etc.).

## 1. Onde está o projeto e como rodar
- **Pasta:** `G:\Meu Drive\AI-Projects-Repos\Novo-Nexo-Journal`
- **Python:** 3.12.10 (`.venv` já criado; se mover a pasta ou o `pip` reclamar de caminho antigo, recrie com `python -m venv .venv` e `pip install -r requirements.txt`).
- **Comandos principais (PowerShell):**
  ```powershell
  cd "G:\Meu Drive\AI-Projects-Repos\Novo-Nexo-Journal"
  .\.venv\Scripts\python.exe main.py doctor
  .\.venv\Scripts\python.exe main.py test
  .\.venv\Scripts\python.exe main.py generate --period 24h
  .\.venv\Scripts\python.exe main.py render --input data/latest_edition.json
  ```

## 2. Estado atual (17/12/2026)
- **Pipeline 100% local (sem APIs externas):** coleta em 14 feeds RSS/Atom verificados ao vivo (`config/sources.yaml`), extração segura respeitando `robots.txt` e SSRF, filtro político determinístico + anti-spam comercial, validação de datas/fontes (hierarquia A/B/C/D), deduplicação em camadas, score editorial, SQLite (`data/novo_nexo.db`) e exportação `data/latest_edition.json`.
- **Template HTML5 broadsheet (`radar/templates/newspaper.html`):**
  - Folha dupla aberta no desktop com dobra central e virada lateral 3D (`←` / `→`, cantos dobrados, swipe touch).
  - Som procedural de virada de página via Web Audio API (100% offline, com botão Liga/Mudo).
  - Identidade cromática por caderno, mesa escura (`#272522`), masthead clássico com faixa azul-marinho e dourado, capitular emoldurada e resumo executivo emoldurado.
  - Página "Expediente e Fontes Consultadas" removida a pedido do usuário.
- **Edição atual pronta:** `output/NOVO_NEXO_2026-12-17.html` (10 páginas / 5 folhas duplas, 20 matérias curadas em pt-BR).
- **Testes:** 23/23 passando (`pytest`).

## 3. Prompt pronto para colar em outro modelo de IA

Copie e cole o bloco abaixo ao iniciar uma conversa com outro modelo de IA apontando para esta pasta:

```text
Leia AGENTS.md e HANDOFF_PROJETO.md na raiz de G:\Meu Drive\AI-Projects-Repos\Novo-Nexo-Journal antes de fazer qualquer alteração.

Contexto rápido:
- O projeto é o jornal digital local "NOVO NEXO" (Python 3.12, SQLite, Jinja2, 100% offline, ZERO APIs externas).
- Toda curadoria semântica e redação jornalística em pt-BR é feita diretamente por prompts com você, editando data/latest_edition.json e renderizando com `.\.venv\Scripts\python.exe main.py render --input data/latest_edition.json`.
- Regras absolutas: exclusão total de política, zero spam/cupons, zero invenção de fatos/fontes/datas, sem travessões, sem página de "Expediente e Fontes Consultadas".
- O HTML atual está em output/NOVO_NEXO_2026-12-17.html e o template em radar/templates/newspaper.html.

Primeiro, rode `.\.venv\Scripts\python.exe main.py doctor` e `.\.venv\Scripts\python.exe main.py test` para confirmar o ambiente e aguarde minha próxima instrução de melhoria visual/editorial.
```
