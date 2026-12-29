# AGENTS.md — Novo Nexo Journal (Contrato Agnóstico para Agentes de IA)

Este projeto implementa o **NOVO NEXO**, um jornal digital local em Python com interface CLI e publicação em HTML5 broadsheet (folha dupla, virada lateral 3D e som procedural de papel 100% offline).

**Diretório local (legado, sem `.git`):** `G:\Meu Drive\AI-Projects-Repos\Novo-Nexo-Journal`  
**Repositório oficial (fonte de verdade):** `https://github.com/cadubarbosabr/novo-nexo-journal` (branch `main`, GitHub Actions + GitHub Pages). **Sempre aplicar qualquer alteração diretamente no repositório do GitHub** (clone/edição, build se tocar `ui/`, commit e push em `main`) — nunca deixar mudanças apenas na pasta local.  
**Modo operacional:** **100% local, sem APIs externas pagas** (sem OpenAI API e sem Tavily API). Toda curadoria semântica, revisão editorial e redação jornalística em português brasileiro é executada diretamente por prompts no agente de IA.

---

## 1. Regras Editoriais Inegociáveis
1. **Exclusão absoluta de política:** rejeitar eleições, partidos, candidatos, governos, autoridades políticas, parlamentos, tribunais, disputas institucionais, ideologias, leis em discussão, sanções/tarifas políticas, decisões regulatórias/multas de órgãos governamentais ou matérias cuja substância dependa de conflito político (mesmo como contexto secundário relevante). Na dúvida, rejeitar ou manter em `NEEDS_REVIEW` (nunca publicar automaticamente). Única exceção: os doodles comemorativos do banner podem tratar de datas cívicas (ver `DESIGN_RULES.md`).
2. **Fidelidade factual:** nunca inventar notícias, URLs, datas, números, citações ou segunda confirmação. Toda matéria publicada deve ter fonte verificável (Nível A, B ou C; Nível D é proibido).
3. **Sem spam comercial:** bloquear cupons, códigos promocionais, ofertas de afiliados e boletins agregadores.
4. **Redação:** português brasileiro claro, direto e sem sensacionalismo; **sem travessões**; números em algarismos; separar claramente Fato, Contexto, Análise e Hipótese.
5. **Visual e estrutura do HTML:**
   - Diagramação de jornal broadsheet em **folha dupla** com dobra central, virada lateral 3D, som procedural de virada de página (com botão de mudo) e modo contínuo/impressão.
   - **100% offline:** CSS e JS embutidos no próprio arquivo HTML, sem fontes externas, sem CDN e sem JS remoto.
   - **Sem página "Expediente e Fontes Consultadas"** (as fontes já aparecem clicáveis em cada matéria).
   - **Identidade cromática por caderno** (Tecnologia: azul-petróleo, Ciência: verde-esmeralda, Mercados: âmbar/bronze, Energia: terracota, Saúde: verde-petróleo, Esportes/Entretenimento: carmim, Festas, shows, eventos esportivos, feiras e eventos culturais: magenta editorial, Religião Católica: púrpura, Radar de Descobertas: azul-ardósia).

---

## 2. Arquitetura do Projeto
- `main.py` — ponto de entrada da CLI.
- `config/`:
  - `settings.yaml` — modo `local` (`use_external_apis: false`), prefixo `NOVO_NEXO`, pesos de score.
  - `categories.yaml` — 9 categorias editoriais configuráveis (incluindo `world_events`: Festas, shows, eventos esportivos, feiras e eventos culturais).
  - `sources.yaml` — 23 feeds RSS/Atom. Opções por fonte: `pages` (páginas do feed), `window_hours` (janela própria para fontes lentas) e `fetch_article: false` (site que não permite abrir a página). O arquivo explica as fontes recusadas.
  - `political_filter.yaml` — termos e padrões determinísticos de exclusão política.
- `radar/`:
  - `cli.py`, `config.py`, `models.py`, `database.py`, `workflow.py`, `url_utils.py`.
  - `text_cleanup.py` (limpeza do texto dos feeds) e `translator.py` (tradução; sem tradução a matéria não é publicada).
  - `collectors/` — `rss_collector.py`, `web_search_collector.py` (desativado em modo local), `article_extractor.py`.
  - `engines/` — `research_engine.py`, `political_filter.py`, `source_validator.py`, `duplicate_detector.py`, `curation_engine.py`, `intelligence_engine.py`, `editorial_engine.py`.
  - `publishers/` — `html_generator.py`, `pdf_generator.py` (Playwright opcional).
  - `templates/newspaper.html` — template Jinja2 do jornal broadsheet.
- `tests/` — testes automatizados (`pytest`).
- `data/` — banco SQLite (`novo_nexo.db`) e `latest_edition.json`.
- `output/` — edições geradas (`NOVO_NEXO_YYYY-MM-DD.html`).
- `logs/` — logs com redação automática de segredos.

---

## 3. Fluxo Padrão por Prompt
Quando o usuário pedir uma nova edição (ex.: *"Gere a edição de hoje do Novo Nexo"*):

1. **Coleta e pré-curadoria local:**
   ```powershell
   .\.venv\Scripts\python.exe main.py generate --period 24h
   ```
   *(Ajuste `--period 7d|15d|30d` e `--categories technology,science,energy` conforme pedido.)*
2. **Curadoria semântica e redação pelo agente:**
   - Ler `data/latest_edition.json`, descartar qualquer resquício político, comercial ou de baixo sinal, traduzir e redigir manchetes, linhas finas, corpo explicativo, "Por que importa", resumo executivo, *Radar de Descobertas* e *Tendências* em português brasileiro jornalístico (preservando rigorosamente as fontes, URLs e datas originais).
3. **Renderização final:**
   ```powershell
   .\.venv\Scripts\python.exe main.py render --input data/latest_edition.json
   ```
4. **Validação:**
   ```powershell
   .\.venv\Scripts\python.exe main.py doctor
   .\.venv\Scripts\python.exe main.py test
   ```
