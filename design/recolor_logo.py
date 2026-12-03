"""Recolore a logo Gabriel Bento de ouro/grafite para vermelho/preto.

O ouro vira vermelho mantendo o brilho de cada pixel (o relevo metálico
continua legivel); o grafite vira preto. Saida em PNG transparente.
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
ORIGEM = RAIZ / "assets-originais" / "LOGO COLORIDA.png"
SAIDA = RAIZ / "site" / "assets"


def vermelho_preto(px: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    r, g, b, a = px
    if a < 12:
        return (0, 0, 0, 0)

    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
    # Ouro tem azul bem abaixo do vermelho; grafite e neutro.
    eh_ouro = (r - b) > 22 and r > 50

    if eh_ouro:
        # Rampa de vermelho: sombra vinho -> vermelho vivo no brilho.
        return (
            min(255, int(70 + 185 * lum**0.85)),
            min(255, int(6 + 26 * lum**2.2)),
            min(255, int(8 + 24 * lum**2.2)),
            a,
        )
    return (int(12 + 30 * lum), int(11 + 29 * lum), int(10 + 28 * lum), a)


def main() -> int:
    if not ORIGEM.exists():
        print(f"logo nao encontrada: {ORIGEM}", file=sys.stderr)
        return 1

    SAIDA.mkdir(parents=True, exist_ok=True)
    img = Image.open(ORIGEM).convert("RGBA")
    novo = Image.new("RGBA", img.size)
    novo.putdata([vermelho_preto(p) for p in img.getdata()])

    # Recorte do monograma, medido por alfa: topo do arquivo ate a linha vazia.
    caixa = novo.getbbox()
    if not caixa:
        print("logo vazia depois do recolor", file=sys.stderr)
        return 1
    topo = novo.crop((caixa[0], caixa[1], caixa[2], caixa[1] + 519))

    inteira = SAIDA / "logo-gabriel-bento-vermelho.png"
    monograma = SAIDA / "logo-gb-vermelho.png"
    novo.save(inteira)
    topo.save(monograma)
    print(f"{inteira.name}: {novo.width}x{novo.height}")
    print(f"{monograma.name}: {topo.width}x{topo.height}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
