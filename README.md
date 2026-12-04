# GB Notícias

Portal de notícias regional de **Crateús (CE)** e do **Sertão dos Crateús**.

Site estático: HTML, CSS e JavaScript puros, sem build, sem banco de dados, sem
servidor. As notícias e os anúncios são dois arquivos JSON que você edita à mão.
Publicação pelo GitHub Pages a partir da pasta `docs/`.

- **No ar:** https://ugabrielbento.github.io/gb-noticias/
- **Repositório:** https://github.com/ugabrielbento/gb-noticias
- **Protótipo aprovado:** `design/gb-noticias.fig`
- **Público:** moradores de Crateús e dos 13 municípios do Sertão dos Crateús

---

## Para quem não programa

Leia [`MANUAL.md`](MANUAL.md). Ele explica, passo a passo:

- como ver o site no seu computador;
- como publicar uma notícia;
- como cadastrar um anunciante;
- como tirar um anúncio do ar;
- o que **nunca** mexer.

## Para quem programa

### Estrutura

```
GB Notícias/
├─ AGENTS.md              Regras do projeto para agentes de IA
├─ README.md              Este arquivo
├─ site/                  Fonte do site (é aqui que se edita)
│  ├─ index.html          Página inicial
│  ├─ styles.css          Estilos
│  ├─ fontes.css          @font-face das fontes hospedadas (gerado)
│  ├─ app.js              Lê os JSON e monta a página
│  ├─ data/
│  │  ├─ noticias.json    As notícias
│  │  ├─ anuncios.json    Os anúncios contratados
│  │  └─ categorias.json  As editorias
│  └─ assets/             Imagens e logos
├─ docs/                  Cópia publicada (gerada, não editar)
├─ design/                Protótipo .fig e geradores de imagem
├─ assets-originais/      Arquivos-fonte da marca (cdr, aep, pdf)
└─ scripts/
   ├─ verificar.py        Confere os dados antes de publicar
   ├─ baixar_fontes.py    Baixa Newsreader/Inter e gera site/fontes.css
   └─ publicar.ps1        Verifica, copia site/ para docs/ e sobe a versão
```

### Comandos

```powershell
# abrir no navegador
uv run python -m http.server 8000 --directory site

# conferir os dados antes de publicar
uv run python scripts/verificar.py

# rebaixar as fontes (só quando trocar a tipografia)
uv run python scripts/baixar_fontes.py

# publicar (verifica + copia para docs/ + sobe o ?v=)
powershell -ExecutionPolicy Bypass -File scripts\publicar.ps1
```

Não existe `python` global nesta máquina — use sempre `uv run python`.

### Regras que não se quebram

1. **Edite `site/`, nunca `docs/`.** `docs/` é cópia gerada.
2. **Toda mudança visual passa pelo protótipo** em `design/gb-noticias.fig`,
   pelo MCP OpenPencil, com aprovação antes de tocar no `site/`. Detalhes em
   `AGENTS.md`.
3. **Depois de publicar, teste.** `scripts/publicar.ps1` já sobe o `?v=` do
   CSS e do JS; se editar à mão, suba também.
4. **Rótulo "Publicidade" em todo anúncio.** Anúncio nunca se confunde com
   notícia — exigência do CONAR e do bom jornalismo.

### Formato dos dados

`site/data/noticias.json`

```json
{
  "noticias": [
    {
      "id": "asfalto-sao-vicente",
      "titulo": "Asfalto prometido em 2023 chega ao bairro São Vicente",
      "resumo": "Moradores convivem há três anos com buracos e poeira.",
      "data": "2026-12-03",
      "categoria": "crateus",
      "fonte": "Gabriel Bento",
      "imagem": "assets/obra.jpg",
      "destaque": true,
      "url": ""
    }
  ]
}
```

| Campo | Obrigatório | Observação |
|---|---|---|
| `id` | sim | único, sem acento nem espaço |
| `titulo` | sim | sem ponto final |
| `resumo` | sim | 1 a 2 frases |
| `data` | sim | `AAAA-MM-DD`; o site ordena por ela |
| `categoria` | sim | precisa existir em `categorias.json` |
| `fonte` | sim | autor ou veículo |
| `imagem` | não | caminho dentro de `site/`; vazio = card sem foto |
| `destaque` | não | `true` põe na manchete |
| `url` | não | link externo; vazio = card sem link |

`site/data/anuncios.json`

```json
{
  "anuncios": [
    {
      "id": "mega-fitness",
      "anunciante": "Mega Fitness Academia",
      "tipo": "loja",
      "ramo": "Academia",
      "bairro": "Centro",
      "contato": "(88) 9 9999-0000",
      "whatsapp": "",
      "imagem": "assets/anuncios/mega-fitness-logo.png",
      "chamada": "Matrícula grátis no plano anual",
      "apoio": "Musculação, funcional e acompanhamento.",
      "url": "",
      "inicio": "2026-12-01",
      "fim": "2027-12-31",
      "posicoes": ["retangulo", "meia-pagina", "guia", "faixa-mobile"],
      "destaque": true
    }
  ]
}
```

| Campo | Obrigatório | Observação |
|---|---|---|
| `id` | sim | único |
| `anunciante` | sim | nome que aparece |
| `tipo` | sim | `loja`, `prefeitura`, `estado` ou `federacao` |
| `inicio` / `fim` | sim | contrato; fora do período o anúncio não aparece |
| `posicoes` | sim | `retangulo` (300×250), `meia-pagina` (300×600), `guia`, `faixa-mobile` (320×100) |
| `imagem` | banners | caminho dentro de `site/` |
| `contato` | guia | telefone exibido na lista |
| `url` / `whatsapp` | não | destino do clique |

### Card de compartilhamento (Discord, WhatsApp, X, Facebook)

O preview do link vem das tags `og:` no `index.html` e da imagem
`site/assets/social/card-2026-v1.jpg` (1200×630, JPG, 110 KB), gerada por
`scripts/gerar_card.py`.

Três regras que já custaram tempo:

1. **`og:image` e `og:url` têm de ser absolutos.** Caminho relativo não gera
   preview.
2. **JPG, não WebP.** WhatsApp e Discord não renderizam WebP no preview.
   Acima de ~300 KB o preview também é descartado.
3. **Trocar a arte exige trocar o nome do arquivo.** Os scrapers guardam o card
   pela URL. Ao mudar o visual, gere `card-2026-v2.jpg`, atualize as tags e
   publique.

**Discord** guarda o preview por URL e não tem ferramenta de re-scrape. Se a
URL já foi colada antes das tags existirem, ela fica sem card: use uma URL nova
(`?v=2`, que não muda o `canonical`) ou outra página.

### Verificação
`scripts/verificar.py` aborta se achar JSON inválido, campo vazio, data fora do
formato, categoria inexistente, id repetido ou imagem faltando. Rode antes de
publicar; o `publicar.ps1` roda sozinho.

### Versionamento

Repositório Git local. `design/` e `assets-originais/` entram no commit; o
`.fig` é a referência visual do projeto e precisa ser preservado.

---

## Créditos e licença

© 2026 GB Notícias. Textos e fotos editoriais são do veículo. As imagens de
apoio do protótipo foram geradas por IA e **devem ser substituídas por fotos
reais com crédito** antes de qualquer publicação.
