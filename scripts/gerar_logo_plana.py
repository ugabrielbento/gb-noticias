"""Gera a marca GB em versao plana, para site e favicon.

Roda com `uv run --with pillow python scripts/gerar_logo_plana.py`.

O monograma original tem relevo metalico, brilho e bevel. Em 52 px (o tamanho
do cabecalho) e em 32 px (favicon) isso vira mancha: a borda serrilha e o
contraste cai. A forma, porem, e boa - entao o trabalho aqui e so remover as
camadas de acabamento, preservando a silhueta.

Regras:
  - o ouro do original vira o vermelho da marca; o grafite, a tinta;
  - a versao branca (para fundo vermelho) e toda branca;
  - o alfa original e preservado, para a logo continuar recortada.
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
ORIGEM = RAIZ / "assets-originais" / "LOGO COLORIDA.png"
SAIDA = RAIZ / "site" / "assets"

VERMELHO = (193, 18, 31)
TINTA = (22, 20, 18)
BRANCO = (255, 255, 255)
PAPEL = (251, 249, 244)
# Altura do monograma no arquivo original (medida por alfa).
ALTURA_MONOGRAMA = 519


def achatar(cor_ouro: tuple, cor_grafite: tuple) -> Image.Image:
    src = Image.open(ORIGEM).convert("RGBA")
    src = src.crop((0, 0, src.width, ALTURA_MONOGRAMA))

    saida = Image.new("RGBA", src.size, (0, 0, 0, 0))
    px_src = src.load()
    px_out = saida.load()

    for y in range(src.height):
        for x in range(src.width):
            r, g, b, a = px_src[x, y]
            if a < 12:
                continue
            ouro = (r - b) > 22 and r > 50
            c = cor_ouro if ouro else cor_grafite
            px_out[x, y] = (c[0], c[1], c[2], a)

    return saida.crop(saida.getbbox())


def favicon(monograma: Image.Image, tamanho: int = 32) -> Image.Image:
    """Favicon com fundo de papel: o monograma sozinho some na aba do navegador."""
    lado = tamanho
    icone = Image.new("RGBA", (lado, lado), (*PAPEL, 255))
    margem = int(lado * 0.12)
    altura = lado - margem * 2
    largura = int(monograma.width * altura / monograma.height)
    pequeno = monograma.resize((largura, altura), Image.LANCZOS)
    icone.paste(pequeno, ((lado - largura) // 2, margem), pequeno)
    return icone


def main() -> int:
    if not ORIGEM.exists():
        print(f"logo nao encontrada: {ORIGEM}", file=sys.stderr)
        return 1

    SAIDA.mkdir(parents=True, exist_ok=True)

    colorida = achatar(VERMELHO, TINTA)
    colorida.save(SAIDA / "logo-gb-plana.png", optimize=True)

    branca = achatar(BRANCO, BRANCO)
    branca.save(SAIDA / "logo-gb-plana-branca.png", optimize=True)

    icone = favicon(colorida)
    icone.save(SAIDA / "favicon.png", optimize=True)
    icone.save(SAIDA / "favicon.ico", sizes=[(32, 32), (16, 16)])

    for nome in ("logo-gb-plana.png", "logo-gb-plana-branca.png", "favicon.png", "favicon.ico"):
        caminho = SAIDA / nome
        img = Image.open(caminho)
        print(f"{nome}: {img.width}x{img.height} {caminho.stat().st_size / 1024:.0f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
