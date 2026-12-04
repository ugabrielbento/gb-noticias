# GB Notícias — notas para agentes

Portal de notícias regional de **Crateús (CE)** e do Sertão dos Crateús. Site
estático (HTML/CSS/JS puro, sem build), publicado pelo GitHub Pages a partir de
`docs/`.

Leia também `README.md` (técnico) e `MANUAL.md` (leigo).

## Leis: toda mudança visual tem referência em `design/gb-noticias.fig`

Mesmas leis do projeto Catecismo. Se a alteração muda o que o visitante vê —
HTML/CSS, texto na tela, nova tela, cor, tipografia, espaçamento, novo asset —
ela **também** precisa existir em `design/gb-noticias.fig`, na mesma tarefa.

### Aprovação antes de tocar no site (portão obrigatório)

1. Descreva a mudança e faça o protótipo **no `.fig` pelo MCP OpenPencil**
   (nunca editando o arquivo).
2. **Pare e peça aprovação do usuário** sobre o protótipo gerado.
3. Só depois da aprovação explícita altere `site/` e replique em `docs/`.

Sem "aprovado", não há mudança visual. Os arquivos em `site/` hoje são de um
rascunho anterior ao protótipo e **não** representam o layout aprovado.

### Como mexer no protótipo

- Só pelo MCP OpenPencil. Abrir com o root `C:\Users\User`:
  `open_document({path: "Documents/GB Notícias/design/gb-noticias.fig"})`.
- Esta versão do OpenPencil salva **`.fig`**, não `.pen`.
- Ler antes de mexer: `get_page_tree`, `describe`, `get_node`. Alterar:
  `update_node`, `set_fill`, `set_font`, `set_layout`, `render`. Ver:
  `export_image`. Gravar: `save_document`.
- Cores são variáveis do documento (`papel`, `tinta`, `tinta-suave`, `linha`,
  `destaque`, `destaque-escuro`, `destaque-fundo`, `fundo-alt`, `branco`):
  troque o valor da variável, não o hex de cada layer.
- Telas: `Home — Desktop` (1440, com barra lateral de 300 px) e
  `Home — Mobile` (390), lado a lado.
- Imagens do documento têm de ser PNG (WebP não decodifica).
- Quirks do renderizador já descobertos:
  - `lineHeight={1.15}` vira **1,15 px**; use `lineHeight="115%"`.
  - texto de uma linha não leva `w`; texto que quebra leva
    `w="fill"` + `textAutoResize="height"`.
  - frame sem `bg` exporta **preto**; defina `bg` sempre.
  - `<Image>` não existe no JSX; use um `Frame` e `set_image_fill`.
  - `rounded={999}` em frame de altura automática gera círculo: use altura fixa.
  - `bg={undefined}` também cai em preto; omita a prop.
- `design/recolor_logo.py` gera as logos vermelho/preto a partir de
  `assets-originais/LOGO COLORIDA.png`.

## Comandos

- Não existe `python` global — use `uv run python ...`.
- Servir local: `uv run python -m http.server 8000 --directory site`.
- Verificar dados: `uv run python scripts/verificar.py` (código 1 = erro).
- Rebaixar fontes: `uv run python scripts/baixar_fontes.py`.
- Publicar: `powershell -ExecutionPolicy Bypass -File scripts\publicar.ps1`.
- Card social: `uv run --with pillow python scripts/gerar_card.py`.

## Card social (Discord, WhatsApp, X, Facebook)

- `site/assets/social/card-2026-v1.jpg` (1200×630, JPG, ~110 KB), gerado por
  `scripts/gerar_card.py`. Registrado como tela `Card social` no `.fig`.
- `og:image` e `og:url` são **absolutos**. WebP não renderiza em WhatsApp e
  Discord; acima de ~300 KB o preview é descartado.
- **O nome do arquivo carrega a versão.** Scrapers guardam o card pela URL:
  para trocar a arte, gere `v2`, atualize as tags e publique.
- Discord não tem re-scrape: URL já colada antes das tags fica sem card. Use
  `?v=2` (não muda o `canonical`).

## `docs/` é cópia publicada de `site/`

Edite `site/`, nunca `docs/`. O `scripts/publicar.ps1` faz a cópia e o
cache-busting (`styles.css?v=N`, `app.js?v=N` no `index.html`). Se editar à mão,
suba o número você mesmo, senão quem já visitou continua na versão velha.

## Dados

- `site/data/noticias.json` — `{ "noticias": [...] }`. Campo `destaque: true`
  põe na manchete; `imagem` é caminho relativo a `site/`.
- `site/data/anuncios.json` — `{ "anuncios": [...] }`. `posicoes` aceita
  `retangulo` (300×250), `meia-pagina` (300×600), `guia` e `faixa-mobile`
  (320×100). `inicio`/`fim` são o contrato: fora do período o anúncio não
  aparece. `tipo` é `loja`, `prefeitura`, `estado` ou `federacao`. Posição sem
  anúncio mostra a arte "Anuncie aqui" — **nunca** preencher com anunciante
  fictício.
- `site/data/categorias.json` — editorias. Categoria de notícia precisa existir
  aqui, senão o verificador aborta.
- Imagens em `site/assets/`, anúncios em `site/assets/anuncios/`. JPG/PNG abaixo
  de ~200 KB.

- **No ar:** https://ugabrielbento.github.io/gb-noticias/ (GitHub Pages, fonte em `docs/`)

## Identidade

- Logo: monograma GB vermelho/preto (`site/assets/logo-gb-vermelho.png`) +
  wordmark (`logo-gabriel-bento-vermelho.png`).
- Cores: `papel #FBF9F4`, `tinta #161412`, `tinta-suave #5B544C`,
  `linha #E2DDD2`, `destaque #C1121F`, `destaque-escuro #8C0D14`,
  `destaque-fundo #F7E7E7`, `fundo-alt #F3EFE8`.
- Tipografia: títulos em `Newsreader`, texto e navegação em `Inter`. As duas
  são **hospedadas no site** (`site/assets/fontes/*.woff2` + `site/fontes.css`,
  gerados por `scripts/baixar_fontes.py`) — não use link do Google Fonts.
  `Newsreader` é variável (peso 200–800) e tem itálico; use o itálico em
  reportagem longa.
- Referências de roupagem: NYT/Guardian (hierarquia manchete→chamadas→colunas),
  Folha/G1 (plantão e últimas por horário), FT/Estadão (linha fina e kicker).
- Regional real: 13 municípios do Sertão dos Crateús, 13 distritos, BR-226,
  adutora do Poti, AL-CE, Uece, COOPERAMUNS.

## Ética editorial (não negociável)

- Todo anúncio leva o rótulo **"Publicidade"** e o selo **"Anunciante"** no guia:
  exigência do CONAR e do bom jornalismo.
- Anúncio nunca ocupa posição que se confunda com manchete.
- Não inventar dado, fonte ou declaração. Texto de protótipo é exemplo e precisa
  ser substituído antes de publicar.
- Imagens geradas por IA são só de diagramação; ao publicar, trocar por foto
  real com crédito.

## Pastas que não são o produto

- `design/` — protótipo `.fig`, geradores e prévias. Não editar o `.fig` fora do
  MCP.
- `assets-originais/` — arquivos-fonte da marca (`.cdr`, `.aep`, `.pdf`, PNGs
  grandes). Não são usados pelo site.
