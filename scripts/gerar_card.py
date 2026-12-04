"""Gera o card de compartilhamento (Open Graph) 1200x630.

Roda com `uv run --with pillow python scripts/gerar_card.py`.

Por que JPG e por que o nome carrega a versao:
  - WhatsApp e Discord nao renderizam WebP em preview;
  - os scrapers guardam o card pela URL do arquivo, entao trocar o conteudo com
    o mesmo nome nao atualiza o preview. Ao mudar a arte, suba a versao.

Fontes: baixa o TTF variavel do Google Fonts para design/fontes-cache/ na
primeira execucao (o woff2 do site nao serve para o Pillow).
"""

from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
CACHE = RAIZ / "design" / "fontes-cache"
SAIDA = RAIZ / "site" / "assets" / "social"
FOTO = RAIZ / "site" / "assets" / "obra.jpg"
LOGO = RAIZ / "site" / "assets" / "logo-gb-vermelho.png"

VERSAO = "v1"
NOME = f"card-2026-{VERSAO}.jpg"
LARGURA, ALTURA = 1200, 630

PAPEL = (251, 249, 244)
TINTA = (22, 20, 18)
SUAVE = (91, 84, 76)
VERMELHO = (193, 18, 31)

FONTES = {
    "Newsreader": "https://raw.githubusercontent.com/google/fonts/main/ofl/newsreader/Newsreader%5Bopsz,wght%5D.ttf",
    "Inter": "https://raw.githubusercontent.com/google/fonts/main/ofl/inter/Inter%5Bopsz,wght%5D.ttf",
}


def baixar_fonte(nome: str) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    destino = CACHE / f"{nome}.ttf"
    if not destino.exists():
        with urllib.request.urlopen(FONTES[nome], timeout=40) as r:
            destino.write_bytes(r.read())
    return destino


def fonte(nome: str, tamanho: int, peso: int) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(baixar_fonte(nome)), tamanho)
    try:
        f.set_variation_by_axes([peso])
    except Exception:  # noqa: BLE001 - fonte estatica nao tem eixo
        pass
    return f


def texto_espacado(draw: ImageDraw.ImageDraw, xy, texto, f, cor, espaco) -> None:
    """Desenha com espacamento entre letras (Pillow nao tem tracking)."""
    x, y = xy
    for ch in texto:
        draw.text((x, y), ch, font=f, fill=cor)
        x += draw.textlength(ch, font=f) + espaco


def foto_recortada(caixa: tuple[int, int]) -> Image.Image:
    largura, altura = caixa
    img = Image.open(FOTO).convert("RGB")
    alvo = largura / altura
    original = img.width / img.height
    if original > alvo:
        nova_l = int(img.height * alvo)
        img = img.crop(((img.width - nova_l) // 2, 0, (img.width + nova_l) // 2, img.height))
    else:
        nova_a = int(img.width / alvo)
        img = img.crop((0, (img.height - nova_a) // 2, img.width, (img.height + nova_a) // 2))
    return img.resize((largura, altura), Image.LANCZOS)


def main() -> int:
    for caminho in (FOTO, LOGO):
        if not caminho.exists():
            print(f"arquivo nao encontrado: {caminho}", file=sys.stderr)
            return 1

    card = Image.new("RGB", (LARGURA, ALTURA), PAPEL)
    draw = ImageDraw.Draw(card)

    # Barra de tinta no topo, como no site.
    draw.rectangle((0, 0, LARGURA, 10), fill=TINTA)

    # Coluna da marca
    x = 72
    logo = Image.open(LOGO).convert("RGBA")
    h_logo = 132
    w_logo = int(logo.width * h_logo / logo.height)
    logo = logo.resize((w_logo, h_logo), Image.LANCZOS)
    card.paste(logo, (x - 8, 108), logo)

    y = 268
    draw.text((x, y), "GB Notícias", font=fonte("Newsreader", 96, 700), fill=TINTA)
    y += 118

    regra = fonte("Inter", 19, 600)
    texto_espacado(draw, (x + 2, y), "O SERTÃO DE CRATEÚS, DE CABO A RABO", regra, VERMELHO, 3.2)

    y += 46
    draw.text((x, y), "Crateús · Ceará", font=fonte("Inter", 18, 500), fill=SUAVE)

    # Foto à direita, sangrada na margem
    foto_w, foto_h = 486, 442
    foto = foto_recortada((foto_w, foto_h))
    card.paste(foto, (LARGURA - foto_w - 72, 94))

    # Fio fino separando a base
    draw.rectangle((72, ALTURA - 74, LARGURA - 72, ALTURA - 73), fill=(226, 221, 210))
    draw.text(
        (72, ALTURA - 58),
        "Notícias de Crateús e do Sertão dos Crateús",
        font=fonte("Inter", 17, 400),
        fill=SUAVE,
    )

    SAIDA.mkdir(parents=True, exist_ok=True)
    destino = SAIDA / NOME
    card.save(destino, "JPEG", quality=88, optimize=True, progressive=True)

    kb = destino.stat().st_size / 1024
    print(f"{destino.relative_to(RAIZ)}: {LARGURA}x{ALTURA}, {kb:.0f} KB")
    if kb > 300:
        print("aviso: acima de 300 KB, o preview pode ser descartado", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
