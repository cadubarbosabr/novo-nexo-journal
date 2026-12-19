# NOVO NEXO — Jornal Digital Factual

<p align="left">
  <a href="https://cadubarbosabr.github.io/novo-nexo-journal/" target="_blank" rel="noreferrer">
    <img src="https://img.shields.io/badge/Live%20Edition-GitHub%20Pages-0e75b6?style=flat-square&logo=githubpages&logoColor=white" alt="Live Edition" />
  </a>
  <img src="https://img.shields.io/badge/Automation-GitHub%20Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white" alt="GitHub Actions" />
  <img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.12+" />
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" alt="MIT License" />
  </a>
</p>

Curador editorial automatizado em **Python** que coleta, valida, filtra e publica diariamente um jornal digital factual (**sem política**), com leitura estilo *Atlas Broadsheet*, histórico em SQLite e publicação automática via **GitHub Actions → GitHub Pages**.

🌐 **Edição ao vivo:** [cadubarbosabr.github.io/novo-nexo-journal](https://cadubarbosabr.github.io/novo-nexo-journal/)

## Princípios editoriais
- **Operação 100% local (sem APIs externas):** coleta direta em feeds públicos RSS/Atom verificados (`config/sources.yaml`), extração local segura, filtro político determinístico, deduplicação, pontuação editorial e publicação HTML5 sem depender de chaves OpenAI ou Tavily.
- **Exclusão absoluta de política:** filtro determinístico rigoroso e configurável (`config/political_filter.yaml`). Conteúdos ambíguos vão para `NEEDS_REVIEW` e nunca são publicados automaticamente.
- **Fontes verificáveis:** hierarquia A/B/C/D (fontes Nível D são bloqueadas), normalização de datas em UTC sem inventar datas ausentes, deduplicação em camadas e auditoria de links.
- **Leitura em formato de jornal digital:** navegação lateral 3D página a página (setas `←`/`→`, clique nos cantos da folha, gesto swipe em telas touch) com alternância para modo rolagem contínua, 100% offline.
- **Automação diária:** workflow [`.github/workflows/daily-edition.yml`](.github/workflows/daily-edition.yml) gera e publica automaticamente a nova edição no GitHub Pages.

## Requisitos
- **Python 3.12 ou superior** (Windows PowerShell, Linux ou macOS).
- Nenhuma chave de API externa é necessária.
- **Playwright** opcional apenas se desejar exportação PDF (`pip install playwright` e `playwright install chromium`).

## Instalação rápida (Windows / PowerShell)

```powershell
# Clonar o repositório
git clone https://github.com/cadubarbosabr/novo-nexo-journal.git
cd novo-nexo-journal

# Criar ambiente virtual com Python 3.12
py -3.12 -m venv .venv
# (ou: python -m venv .venv)

# Ativar ambiente virtual
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1

# Atualizar pip e instalar dependências
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Exportação PDF opcional (Playwright)
```powershell
pip install playwright
playwright install chromium
```
Se o Playwright ou o navegador Chromium não estiverem instalados, a geração do HTML continuará funcionando normalmente.

## Comandos da CLI

```powershell
# Verificar configuração, dependências e permissões
python main.py doctor

# Rodar a suíte de testes automatizados
python main.py test

# Gerar edição de demonstração (sem buscas externas, sinalizada como DEMO)
python main.py demo

# Gerar edição real das últimas 24 horas
python main.py generate --period 24h

# Gerar edição dos últimos 7, 15 ou 30 dias
python main.py generate --period 7d
python main.py generate --period 15d
python main.py generate --period 30d

# Filtrar categorias específicas
python main.py generate --period 24h --categories technology,science,energy

# Gerar HTML e PDF
python main.py generate --period 24h --pdf

# Consultar histórico de edições salvas no SQLite
python main.py history

# Listar fontes configuradas
python main.py sources
```

## Estrutura do projeto

- `main.py`: ponto de entrada da CLI.
- `config/`: configurações editáveis (`settings.yaml`, `categories.yaml`, `sources.yaml`, `political_filter.yaml`).
- `radar/collectors/`: coleta RSS e extração segura de artigos.
- `radar/engines/`: pesquisa, filtro político, validação de fontes/datas, deduplicação, pontuação editorial, inteligência e montagem da edição.
- `radar/publishers/`: geração de HTML5 responsivo offline e exportação PDF opcional.
- `radar/templates/newspaper.html`: template editorial de jornal digital.
- `editions/`: edições geradas e publicadas.
- `tests/`: testes automatizados (`pytest`).
- `data/`: banco SQLite local (`novo_nexo.db`).
- `output/`: saída local das edições (`NOVO_NEXO_YYYY-MM-DD.html` e `.pdf`).
- `logs/`: registros de execução com redação automática de segredos.

## Licença
Distribuído sob licença [MIT](LICENSE).
