# DESIGN_RULES.md — Regras Globais de Exibição do Novo Nexo Journal

Estas regras são **obrigatórias** para qualquer alteração visual, novo caderno, item de navegação ou componente no repositório `cadubarbosabr/novo-nexo-journal`.

## 1. Barra de Navegação e Cabeçalho
- **Bullet obrigatório em todos os itens de caderno e seções especiais** (incluindo `Radar`):
  - Estrutura padrão: `inline-flex items-center gap-1.5` (ou `flex items-center gap-1.5`) + indicador circular:
    ```jsx
    <span
      className="w-1.5 h-1.5 rounded-full shrink-0"
      style={{ backgroundColor: pal.accent }}
    />
    ```
  - A cor vem sempre de `getCategoryPalette(slug).accent` em `ui/src/data/edition.js`.
  - Nunca adicionar link ou botão de seção na barra horizontal sem esse bullet e sem a mesma altura (`min-h-[36px]`), tipografia (`text-[11px] font-editorial-sans font-semibold uppercase tracking-[0.1em]`) e alinhamento.

## 2. Imagens em Estilo Jornal Retrô (Preto e Branco / Escala de Cinza)
- **Toda imagem de matéria deve ser exibida em preto e branco / escala de cinza**, usando a classe global `.retro-photo` definida em `ui/src/index.css`:
  - Estado padrão: `filter: grayscale(100%) contrast(1.08) brightness(0.98) sepia(0.08);`
  - Ao passar o mouse (`:hover` / `.group:hover .retro-photo`): revela a imagem **colorida** (`filter: grayscale(0%) contrast(1.02) brightness(1) sepia(0);`) com transição suave (`0.3s ease`).
  - Moldura fina (`border border-[#cbc2af] bg-[#ebe4d5]`).
- **Link para o site principal da fonte:** sempre em alto destaque (botão/pílula em `#1b2a41` com texto `#faf6ee` e ícone `ArrowUpRight`) na manchete, nos cards de caderno e no modal de leitura (`idx === 0`).
- **Robustez obrigatória:**
  - Usar `loading="lazy"`, `decoding="async"`, `referrerPolicy="no-referrer"`.
  - Tratar falha de carregamento com `onError` para ocultar a imagem sem deixar ícone quebrado.
  - Nunca aceitar URLs fora de `http://` ou `https://` na coleta.

## 3. Idioma e Texto Editorial
- **Todo conteúdo exibido ao leitor deve estar em português do Brasil (`pt-BR`)**, incluindo matérias vindas de feeds estrangeiros (traduzidas automaticamente por `radar/translator.py` em modo gratuito/local).
- Sem travessões (`—` / `–`); números em algarismos.
- A faixa de topo da capa deve usar sempre o rótulo **"Destaque dessa edição"** (nunca *"Síntese da edição"*), destacando de forma clicável a matéria de maior relevância/score da edição.

## 4. Registro Completo de Novos Cadernos
Todo novo caderno (`slug`) deve ser adicionado simultaneamente em:
1. `config/categories.yaml` (nome, ordem, palavras-chave e queries)
2. `config/sources.yaml` (fontes associadas)
3. `ui/src/data/edition.js` (`CATEGORY_ORDER` e `CATEGORY_META` com paleta `light`, `dark` e `soft`)
4. `radar/templates/newspaper.html` (bloco `--sec-accent` e `--sec-tint`)

## 5. Compartilhamento de Matérias
- Os botões (E-mail, WhatsApp, LinkedIn, Facebook e X) ficam na leitura da matéria, em `ui/src/components/ShareButtons.jsx`, com as logos em SVG embutido. Nunca usar widgets ou scripts das redes.
- O link compartilhado é `/materias/DATA/ID.html`, gerado por `scripts/build_pages.py` com título, resumo e foto da matéria para a prévia das redes. Ele abre a edição em `#materia=ID`.

## 6. Doodles Comemorativos no Banner
- O banner da home troca de arte por data (fuso America/Sao_Paulo). Fora dos períodos cadastrados, ele fica exatamente como o normal.
- Nova data: 1 item em `ui/src/doodles/config.js` + a arte em `ui/src/doodles/art/<id>.jsx`. Nenhum outro arquivo muda, além de recompilar o template.
- Datas móveis (Carnaval, Páscoa, Mães, Pais) são calculadas em `ui/src/doodles/dates.js`. Peças comuns às artes ficam em `ui/src/doodles/kit.jsx`.
- A regra de zero política não se aplica aos doodles: datas cívicas (Tiradentes, Dia do Trabalho, Independência, República) são permitidas no banner. Matérias e demais conteúdos seguem a regra normalmente.
- Arte sempre original, em SVG, nas cores dos cadernos, com versão clara e escura e sem marcas ou personagens de terceiros.
- Simular um dia: abrir a home com `?data=AAAA-MM-DD`. Testes: `npm test` em `ui/`.

## 7. Checklist Pré-Push
1. Se qualquer arquivo em `ui/` for alterado, recompilar `radar/templates/atlas_broadsheet.html` via `ui/build.ps1`.
2. Verificar responsividade mobile-first (`360px` a desktop), sem overflow horizontal.
3. Aplicar, commitar e enviar sempre para `cadubarbosabr/novo-nexo-journal` (`main`).
