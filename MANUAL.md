# Manual do GB Notícias

Guia para quem **não programa**. Nenhum passo aqui exige saber código.
Se algo der errado, pare e chame quem cuida do site.

---

## 1. Ver o site no seu computador

1. Abra o **PowerShell** (`Win` → digite `PowerShell` → Enter).
2. Copie e cole este comando, e aperte Enter:

```powershell
cd "C:\Users\User\Documents\GB Notícias"
uv run python -m http.server 8000 --directory site
```

3. Abra o navegador em: **http://localhost:8000**
4. Para parar, volte ao PowerShell e aperte `Ctrl + C`.

> Abrir o `index.html` com duplo clique **não funciona** — a página precisa
> ler os arquivos de dados, e para isso precisa do passo acima.

---

## 2. Publicar uma notícia

Tudo fica em **um arquivo**: `site\data\noticias.json`.
Abra com o **Bloco de Notas** (clique direito → Abrir com → Bloco de Notas).

Cada notícia é um bloco entre chaves. Copie um bloco que já existe, cole logo
abaixo e mude o conteúdo:

```json
{
  "id": "nome-curto-da-noticia",
  "titulo": "O título que aparece grande",
  "resumo": "Uma ou duas frases explicando a notícia.",
  "data": "2026-12-03",
  "categoria": "crateus",
  "fonte": "Gabriel Bento",
  "imagem": "assets/nome-da-foto.jpg",
  "destaque": false,
  "url": ""
}
```

### As 8 regras de ouro

1. **Vírgula entre os blocos.** O último da lista não tem vírgula depois.
   Esquecer a vírgula é o erro mais comum.
2. **Aspas sempre nos textos.** `"titulo": "Texto"` — não `"titulo": Texto`.
3. **`id` sem acento, sem espaço, sem maiúscula.** Ex.: `obra-sao-vicente`.
4. **`data` no formato `AAAA-MM-DD`.** 3 de dezembro de 2026 = `2026-12-03`.
5. **`categoria`** só pode ser uma destas: `crateus`, `politica`, `economia`,
   `educacao`, `saude`, `esporte`, `cultura`, `sertao`.
6. **`destaque`**: `true` para ir para a manchete, `false` para o resto.
   Use **um só** `true` por dia.
7. **Foto**: coloque o arquivo em `site\assets\` e escreva só o caminho
   (`assets/foto.jpg`). Sem foto, deixe `""`.
8. **Não apague as chaves `{ }` nem os colchetes `[ ]`.**

Depois de salvar:

```powershell
uv run python scripts/verificar.py
```

Se aparecer `0 erro(s)`, está certo. Se aparecer `ERRO`, ele diz a linha e o
problema — corrija e rode de novo.

---

## 3. Cadastrar um anunciante

Arquivo: `site\data\anuncios.json`.

**Passo 1 — a arte.** Peça ao anunciante a peça nos tamanhos certos, ou monte:

| Posição | Tamanho | Onde aparece |
|---|---|---|
| `retangulo` | 300 × 250 px | topo da barra lateral |
| `meia-pagina` | 300 × 600 px | meio da barra lateral |
| `faixa-mobile` | 320 × 100 px | celular |
| `guia` | só nome e telefone | lista "Guia de Crateús" |

Posição sem anúncio contratado mostra a arte **"Anuncie aqui"**. Órgãos
públicos (prefeitura, estado, União) entram nas mesmas posições, com
`"tipo": "prefeitura"`, `"estado"` ou `"federacao"`.

Salve o arquivo em `site\assets\anuncios\` (PNG ou JPG).

**Passo 2 — o cadastro.** Copie o bloco e preencha:

```json
{
  "id": "nome-da-loja",
  "anunciante": "Nome que aparece",
  "tipo": "loja",
  "ramo": "Academia",
  "bairro": "Centro",
  "contato": "(88) 9 9999-0000",
  "whatsapp": "",
  "imagem": "assets/anuncios/nome-da-arte.png",
  "chamada": "Frase curta de oferta",
  "apoio": "Uma linha de apoio.",
  "url": "",
  "inicio": "2026-12-01",
  "fim": "2027-12-31",
  "posicoes": ["retangulo", "guia"],
  "destaque": true
}
```

Regras:

- **`tipo`**: `loja`, `prefeitura`, `estado` ou `federacao`.
- **`inicio` e `fim`** são o contrato. **Fora desse período o anúncio some do
  site sozinho** — não é preciso apagar nada.
- **`destaque: true`** só para **um** anunciante (o primeiro).
- **Nunca** tire o rótulo "Publicidade": é exigência legal (CONAR).

---

## 4. Tirar um anúncio do ar

Duas formas, as duas corretas:

- **Contrato venceu:** não faça nada. O site já ignora após a data `fim`.
- **Antes do prazo:** mude `"fim"` para ontem, ou apague o bloco inteiro
  (cuidado com a vírgula do vizinho).

---

## 5. Publicar as mudanças na internet

```powershell
pwsh scripts/publicar.ps1
```

Esse comando: confere os dados, copia `site\` para `docs\` e sobe a versão do
CSS/JS (para o visitante não ver a página velha). Se der erro, **nada é
publicado** — é de propósito.

---

## 6. O que NUNCA mexer

| Pasta / arquivo | Por quê |
|---|---|
| `docs\` | É cópia gerada. Editar ali some na próxima publicação. |
| `design\` | Protótipo aprovado. Só se mexe pelo OpenPencil. |
| `assets-originais\` | Arquivos-fonte da marca (`.cdr`, `.aep`, `.pdf`). |
| `index.html`, `styles.css`, `app.js` | É código. Mudança visual passa pelo protótipo primeiro. |

---

## 7. Problemas comuns

| Sintoma | Causa provável | Solução |
|---|---|---|
| Página em branco | abriu com duplo clique | use o passo 1 (servidor) |
| Notícia não aparece | categoria errada ou data inválida | rode `verificar.py` |
| Anúncio sumiu | passou da data `fim` | ajuste as datas |
| Site publicado desatualizado | faltou publicar | `pwsh scripts/publicar.ps1` |
| Visitante vê versão velha | cache | publique de novo (o script sobe o `?v=`) |

---

## 8. Quem procurar

| Assunto | Responsável |
|---|---|
| Conteúdo e fotos | redação |
| Código e publicação | responsável técnico |
| Contrato de anúncio | comercial |
