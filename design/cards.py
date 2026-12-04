"""Explora cartoes de compartilhamento e uma versao plana da marca.

Nao publica nada: escreve em design/previews/ para escolha.
Roda com `uv run --with pillow python design/cards.py`.
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
CACHE = RAIZ / "design" / "fontes-cache"
SAIDA = RAIZ / "design" / "previews"

COLORIDA = RAIZ / "assets-originais" / "LOGO COLORIDA.png"
FOTO_SERTAO = RAIZ / "site" / "assets" / "hero-sertao.jpg"
FOTO_OBRA = RAIZ / "site" / "assets" / "obra.jpg"

LARGURA, ALTURA = 1200, 630
PAPEL = (251, 249, 244)
TINTA = (22, 20, 18)
SUAVE = (91, 84, 76)
VERMELHO = (193, 18, 31)
BRANCO = (255, 255, 255)
LINHA = (226, 221, 210)


def fonte(nome: str, tamanho: int, peso: int) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(CACHE / f"{nome}.ttf"), tamanho)
    try:
        f.set_variation_by_axes([peso])
    except Exception:  # noqa: BLE001
        pass
    return f


def texto_espacado(draw, xy, texto, f, cor, espaco):
    x, y = xy
    for ch in texto:
        draw.text((x, y), ch, font=f, fill=cor)
        x += draw.textlength(ch, font=f) + espaco


def marca_plana(altura: int, cor_g: tuple, cor_b: tuple) -> Image.Image:
    """Achata o monograma 3D em duas cores, preservando a forma.

    O ouro do original vira `cor_g`; o grafite, `cor_b`. O relevo some: sobra a
    silhueta, que e a parte que identifica a marca.
    """
    src = Image.open(COLORIDA).convert("RGBA")
    src = src.crop((0, 0, src.width, 519))  # so o monograma

    saida = Image.new("RGBA", src.size, (0, 0, 0, 0))
    px_src = src.load()
    px_out = saida.load()

    for y in range(src.height):
        for x in range(src.width):
            r, g, b, a = px_src[x, y]
            if a < 12:
                continue
            ouro = (r - b) > 22 and r > 50
            c = cor_g if ouro else cor_b
            px_out[x, y] = (c[0], c[1], c[2], a)

    caixa = saida.getbbox()
    saida = saida.crop(caixa)
    largura = int(saida.width * altura / saida.height)
    return saida.resize((largura, altura), Image.LANCZOS)


def foto(caminho: Path, caixa: tuple[int, int]) -> Image.Image:
    largura, altura = caixa
    img = Image.open(caminho).convert("RGB")
    alvo = largura / altura
    if img.width / img.height > alvo:
        nova = int(img.height * alvo)
        img = img.crop(((img.width - nova) // 2, 0, (img.width + nova) // 2, img.height))
    else:
        nova = int(img.width / alvo)
        img = img.crop((0, (img.height - nova) // 2, img.width, (img.height + nova) // 2))
    return img.resize((largura, altura), Image.LANCZOS)


def card_foto_escura() -> Image.Image:
    """A — foto sangrada com scrim: estilo Guardian/NYT."""
    card = foto(FOTO_SERTAO, (LARGURA, ALTURA)).convert("RGBA")

    scrim = Image.new("RGBA", (LARGURA, ALTURA), (0, 0, 0, 0))
    d = ImageDraw.Draw(scrim)
    for y in range(ALTURA):
        t = max(0.0, (y - 150) / (ALTURA - 150))
        alpha = int(235 * t ** 1.15)
        d.line((0, y, LARGURA, y), fill=(12, 11, 10, alpha))
    card = Image.alpha_composite(card, scrim)

    d = ImageDraw.Draw(card)
    d.rectangle((0, 0, LARGURA, 8), fill=VERMELHO)

    y = 360
    texto_espacado(d, (72, y), "CRATEÚS · CEARÁ", fonte("Inter", 17, 700), (255, 255, 255), 3.4)
    y += 44
    d.text((68, y), "GB Notícias", font=fonte("Newsreader", 104, 700), fill=BRANCO)
    y += 132
    d.rectangle((72, y, 72 + 64, y + 5), fill=VERMELHO)
    y += 26
    d.text((72, y), "O Sertão de Crateús, de cabo a rabo",
           font=fonte("Inter", 21, 400), fill=(238, 234, 226))
    return card.convert("RGB")


def card_papel() -> Image.Image:
    """B — capa de jornal: papel, tipografia grande, faixa de foto."""
    card = Image.new("RGB", (LARGURA, ALTURA), PAPEL)
    d = ImageDraw.Draw(card)

    d.rectangle((0, 0, LARGURA, 12), fill=TINTA)
    texto_espacado(d, (72, 58), "CRATEÚS · CEARÁ · DESDE 2026",
                   fonte("Inter", 15, 700), VERMELHO, 3.2)

    d.text((68, 96), "GB Notícias", font=fonte("Newsreader", 148, 700), fill=TINTA)

    d.rectangle((72, 290, LARGURA - 72, 293), fill=TINTA)
    d.rectangle((72, 298, LARGURA - 72, 299), fill=LINHA)

    d.text((72, 322), "O Sertão de Crateús, de cabo a rabo",
           font=fonte("Inter", 24, 400), fill=SUAVE)

    faixa = foto(FOTO_OBRA, (LARGURA, 176))
    card.paste(faixa, (0, ALTURA - 176))
    d.rectangle((0, ALTURA - 180, LARGURA, ALTURA - 176), fill=VERMELHO)
    return card


def card_vermelho() -> Image.Image:
    """C — cor da marca: vermelho chapado, monograma branco (estilo G1/BBC)."""
    card = Image.new("RGB", (LARGURA, ALTURA), VERMELHO)
    d = ImageDraw.Draw(card)

    simbolo = marca_plana(150, BRANCO, BRANCO)
    card.paste(simbolo, (72, 96), simbolo)

    d.text((72, 268), "GB Notícias", font=fonte("Newsreader", 112, 700), fill=BRANCO)

    d.rectangle((72, 402, LARGURA - 72, 405), fill=(255, 255, 255, 90) if False else (226, 120, 126))
    texto_espacado(d, (72, 424), "CRATEÚS · CEARÁ", fonte("Inter", 16, 700), (255, 226, 228), 3.4)
    d.text((72, 462), "O Sertão de Crateús, de cabo a rabo",
           font=fonte("Inter", 22, 400), fill=(255, 236, 238))

    d.rectangle((72, 540, LARGURA - 72, 541), fill=(226, 120, 126))
    d.text((72, 556), "Notícias de Crateús e do Sertão dos Crateús",
           font=fonte("Inter", 17, 400), fill=(250, 214, 217))
    return card


def main() -> int:
    for caminho in (COLORIDA, FOTO_SERTAO, FOTO_OBRA):
        if not caminho.exists():
            print(f"faltando: {caminho}", file=sys.stderr)
            return 1
    if not (CACHE / "Newsreader.ttf").exists():
        print("rode primeiro scripts/baixar_fontes.py para popular design/fontes-cache", file=sys.stderr)
        return 1

    SAIDA.mkdir(parents=True, exist_ok=True)

    plana = marca_plana(320, VERMELHO, TINTA)
    plana.save(SAIDA / "logo-gb-plana.png")

    for nome, gerador in (
        ("card-a-foto.jpg", card_foto_escura),
        ("card-b-papel.jpg", card_papel),
        ("card-c-vermelho.jpg", card_vermelho),
    ):
        img = gerador()
        destino = SAIDA / nome
        img.save(destino, "JPEG", quality=88, optimize=True, progressive=True)
        print(f"{nome}: {destino.stat().st_size / 1024:.0f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
