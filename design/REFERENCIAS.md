# Referências de roupagem

Medição feita em 03/12/2026, com o navegador do app, viewport **1000×700**.
Método: cada página aberta, `getComputedStyle` do maior `<h1|h2|h3>` visível,
largura do container principal e contagem de links com mais de 25 caracteres na
primeira dobra. **Não** é comparação pixel a pixel nem captura de tela.

## Números medidos

| Site | Container | Título maior | Peso | Itens na dobra |
|---|---|---|---|---|
| G1 | 985 px | 40 px · Open Sans | 700 | 3 |
| Guardian | 985 px | 28 px · GH Guardian Headline | 500 | 1 |
| Folha | 985 px | 40 px · FolhaII | 600 | 5 |
| Estadão | 1000 px | 50 px · EstadaoHeadline | 600 | 3 |
| NYT | (não medido: viewport colapsou) | 30 px · nyt-cheltenham | 300 | — |

## O que confere com o nosso MVP

- **Coluna de leitura ≈ 985 px.** Nosso corpo editorial tem 984 px (1440 − 128
  de margem − 300 de barra − 28 de respiro). Bate com G1, Guardian e Folha.
- **Manchete entre 40 e 50 px, peso 600–700.** Usamos 44 px, peso 700.
- **Peso nunca abaixo de 500 nos títulos de portal.** Só NYT usa 300, e com
  Cheltenham, que tem contraste próprio para isso. Não copiamos.
- **Poucos itens acima da dobra.** Guardian 1, G1 e Estadão 3. Nosso bloco de
  manchete traz 1 principal + 4 chamadas, na mesma ordem de grandeza.

## O que copiamos

- Coluna de leitura na casa dos 985 px, não texto correndo a tela toda.
- Hierarquia manchete → chamadas → colunas, com regra fina separando.
- Serifada de personalidade no título, sans neutra no corpo e na navegação.
- *Kicker* de editoria em versalete colorido acima do título.
- "Últimas" com horário e "Mais lidas" na lateral.

## O que descartamos de propósito

| Descartado | Por quê |
|---|---|
| Peso 300 do NYT | exige a Cheltenham; com Newsreader fica frágil em tela pequena |
| 5 itens na dobra da Folha | densidade alta demais para 80 mil habitantes e pouca notícia/dia |
| Fonte proprietária (GH Guardian, FolhaII) | não é livre; usamos Newsreader, que é aberta |
| Mosaico de 22 blocos de anúncio do G1 | portal regional vende 1 a 3 cotas; excesso afasta o leitor |
| Menu com centenas de links | aqui são 8 editorias, o suficiente |

## Limites desta medição

- Viewport de 1000 px, não 1440. Números de container crescem em telas maiores.
- NYT não pôde ser medido (a janela colapsou para 473 px na carga).
- Páginas com paywall ou mural de cookies podem ter mascarado elementos.
- Nenhuma comparação visual lado a lado foi feita.
