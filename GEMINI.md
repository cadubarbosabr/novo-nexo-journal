# GEMINI.md — Novo Nexo Journal

Leia e siga integralmente as instruções de `AGENTS.md` na raiz deste projeto e as diretrizes editoriais de `RADAR_UTIL_ESPECIFICACAO_CLI.md`.

## Regras rápidas
- **Sempre alterar no GitHub:** a fonte de verdade é `cadubarbosabr/novo-nexo-journal` (branch `main`). Sempre fazer alterações, recompilar `radar/templates/atlas_broadsheet.html` (via `ui/build.ps1` se editar `ui/`), commitar e dar `push` no repositório do GitHub — não deixar mudanças apenas na pasta local do Google Drive (que não possui `.git`).
- **Regras globais de exibição:** seguir integralmente `DESIGN_RULES.md` (bullet colorido obrigatório em todo item do cabeçalho incluindo `Radar`, imagens sempre em P&B/escala de cinza via `.retro-photo`, conteúdo sempre em `pt-BR`, faixa **"Destaque dessa edição"**).
- **Zero APIs externas:** não exigir nem configurar OpenAI API ou Tavily API; toda curadoria semântica e redação é conduzida diretamente no agente de IA.
- **Execução local:** usar `.\.venv\Scripts\python.exe main.py ...` no PowerShell.
- **Publicação:** o HTML gerado em `output/NOVO_NEXO_YYYY-MM-DD.html` possui diagramação broadsheet em folha dupla com cores por caderno, virada lateral 3D e som procedural 100% offline, sem página de expediente.
