# NOVO NEXO

Curador automatizado local em Python para pesquisar, validar, filtrar e publicar uma edição em HTML (com exportação opcional para PDF) e histórico em SQLite.

## Princípios editoriais
- **Operação 100% local (sem APIs externas):** coleta direta em feeds públicos RSS/Atom verificados (`config/sources.yaml`), extração local segura, filtro político determinístico, deduplicação, pontuação editorial e publicação HTML5 sem depender de chaves OpenAI ou Tavily.
- **Exclusão absoluta de política:** filtro determinístico rigoroso e configurável (`config/political_filter.yaml`). Conteúdos ambíguos vão para `NEEDS_REVIEW` e nunca são publicados automaticamente.
- **Fontes verificáveis:** hierarquia A/B/C/D (fontes Nível D são bloqueadas), normalização de datas em UTC sem inventar datas ausentes, deduplicação em camadas e auditoria de links.
- **Leitura em formato de jornal digital:** navegação lateral 3D página a página (setas `←`/`→`, clique nos cantos da folha, gesto swipe em telas touch) com alternância para modo rolagem contínua, 100% offline.

## Requisitos
- Windows 11 (ou ambiente compatível) com **Python 3.12 ou superior**.
- Nenhuma chave de API externa é necessária.
- **Playwright** opcional apenas se desejar exportação PDF (`pip install playwright` e `playwright install chromium`).

## Instalação no Windows 11 (PowerShell)

```powershell
# Entrar no diretório do projeto
cd "G:\Meu Drive\AI-Projects-Repos\Novo-Nexo-Journal"

# Criar ambiente virtual com Python 3.12
py -3.12 -m venv .venv
# (ou: python -m venv .venv)

# Se a política de execução impedir a ativação, liberar apenas para a sessão atual:
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

# Ativar ambiente virtual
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
# Verificar configuração, dependências, permissões e credenciais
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
- `radar/collectors/`: coleta RSS, adaptador Tavily e extração segura de artigos.
- `radar/engines/`: pesquisa, filtro político, validação de fontes/datas, deduplicação, pontuação editorial, inteligência e montagem da edição.
- `radar/publishers/`: geração de HTML5 responsivo offline e exportação PDF opcional.
- `radar/templates/newspaper.html`: template editorial de jornal digital.
- `tests/`: testes automatizados (`pytest`).
- `data/`: banco SQLite local (`novo_nexo.db`).
- `output/`: edições publicadas (`NOVO_NEXO_YYYY-MM-DD.html` e `.pdf`).
- `logs/`: registros de execução com redação automática de segredos.
