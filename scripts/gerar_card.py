"""Gera o card de compartilhamento (Open Graph) 1200x630, no desenho escolhido.

Roda com `uv run --with pillow python scripts/gerar_card.py`.

Desenho "cor da marca": vermelho chapado + monograma plano branco, como G1 e
BBC fazem. Escolhido porque o link circula em miniatura no WhatsApp e Discord,
onde cor solida e forma simples sobrevivem e foto com texto nao.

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
LOGO = RAIZ / "assets-originais" / "LOGO COLORIDA.png"

VERSAO = "v2"
NOME = f"card-2026-{VERSAO}.jpg"
LARGURA, ALTURA = 1200, 630

VERMELHO = (193, 18, 31)
VERMELHO_ESCURO = (140, 13, 20)
BRANCO = (255, 255, 255)
ROSA_CLARO = (250, 214, 217)
ROSA_LINHA = (226, 120, 126)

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


def monograma_plano(altura: int) -> Image.Image:
    """Achata o monograma 3D em branco solido, preservando a silhueta.

    O relevo metálico do arquivo original não sobrevive ao tamanho de miniatura:
    em 300 px ele vira mancha. Chapado, a forma continua legível.
    """
    src = Image.open(LOGO).convert("RGBA")
    src = src.crop((0, 0, src.width, 519))  # só o monograma, acima do wordmark

    saida = Image.new("RGBA", src.size, (0, 0, 0, 0))
    px_src, px_out = src.load(), None
    px_out = saida.load()

    for y in range(src.height):
        for x in range(src.width):
            _, _, _, a = px_src[x, y]
            if a < 12:
                continue
            px_out[x, y] = (*BRANCO, a)

    caixa = saida.getbbox()
    saida = saida.crop(caixa)
    largura = int(saida.width * altura / saida.height)
    return saida.resize((largura, altura), Image.LANCZOS)


def main() -> int:
    if not LOGO.exists():
        print(f"logo nao encontrada: {LOGO}", file=sys.stderr)
        return 1

    card = Image.new("RGB", (LARGURA, ALTURA), VERMELHO)
    draw = ImageDraw.Draw(card)

    # Fio escuro no topo: dá acabamento e evita que a peça "flutue" no feed.
    draw.rectangle((0, 0, LARGURA, 10), fill=VERMELHO_ESCURO)

    x = 76
    texto_espacado(draw, (x, 74), "CRATEÚS · CEARÁ · DESDE 2026",
                   fonte("Inter", 15, 700), ROSA_CLARO, 3.2)

    simbolo = monograma_plano(146)
    card.paste(simbolo, (x - 4, 118), simbolo)

    draw.text((x, 292), "GB Notícias", font=fonte("Newsreader", 116, 700), fill=BRANCO)

    draw.rectangle((x, 444, LARGURA - 76, 446), fill=ROSA_LINHA)

    draw.text((x, 470), "O Sertão de Crateús, de cabo a rabo",
              font=fonte("Inter", 23, 400), fill=ROSA_CLARO)

    texto_espacado(draw, (x, 536), "NOTÍCIAS DE CRATEÚS E DO SERTÃO DOS CRATEÚS",
                   fonte("Inter", 13, 600), (250, 214, 217), 2.6)

    SAIDA.mkdir(parents=True, exist_ok=True)
    destino = SAIDA / NOME
    card.save(destino, "JPEG", quality=90, optimize=True, progressive=True)

    kb = destino.stat().st_size / 1024
    print(f"{destino.relative_to(RAIZ)}: {LARGURA}x{ALTURA}, {kb:.0f} KB")
    if kb > 300:
        print("aviso: acima de 300 KB, o preview pode ser descartado", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
