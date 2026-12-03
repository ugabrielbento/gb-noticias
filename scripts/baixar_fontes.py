"""Baixa Newsreader e Inter do Google Fonts e gera site/fontes.css auto-hospedado.

Roda com `uv run python scripts/baixar_fontes.py`.

Por que auto-hospedar: sem depender do Google em tempo de visita, sem requisição
a terceiros e o texto aparece com a fonte certa desde o primeiro paint.

So baixa os subsets `latin` e `latin-ext` (o suficiente para portugues).
Reescreve as URLs do CSS para os arquivos locais em site/assets/fontes/.
"""

from __future__ import annotations

import re
import sys
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DESTINO = RAIZ / "site" / "assets" / "fontes"
CSS_SAIDA = RAIZ / "site" / "fontes.css"

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/122.0 Safari/537.36"
)
FAMILIAS = [
    "Newsreader:ital,wght@0,200..800;1,200..800",
    "Inter:wght@400..700",
]
SUBSETS = {"latin", "latin-ext"}

BLOCO_RE = re.compile(r"/\*\s*([\w-]+)\s*\*/\s*(@font-face\s*\{[^}]+\})", re.S)


def baixar(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def main() -> int:
    # Uma requisicao por familia: o ';' da primeira familia quebra a segunda
    # quando as duas vao na mesma URL.
    css = ""
    for familia in FAMILIAS:
        url_css = f"https://fonts.googleapis.com/css2?family={familia}&display=swap"
        try:
            css += baixar(url_css).decode("utf-8") + "\n\n"
        except Exception as e:  # noqa: BLE001 - queremos a mensagem crua
            print(f"erro ao baixar {familia}: {e}", file=sys.stderr)
            return 1

    DESTINO.mkdir(parents=True, exist_ok=True)
    saida: list[str] = [
        "/* Gerado por scripts/baixar_fontes.py - nao editar a mao. */",
    ]
    baixados = 0
    total_bytes = 0

    for subset, bloco in BLOCO_RE.findall(css):
        if subset not in SUBSETS:
            continue
        m = re.search(r"url\((https://[^)]+\.woff2)\)", bloco)
        if not m:
            continue
        remota = m.group(1)

        familia = re.search(r"font-family:\s*'([^']+)'", bloco)
        peso = re.search(r"font-weight:\s*([\d\s]+);", bloco)
        italico = re.search(r"font-style:\s*(\w+)", bloco)
        if not (familia and peso):
            print(f"bloco sem familia/peso, ignorado: {subset}", file=sys.stderr)
            continue

        nome = (
            f"{familia.group(1).lower().replace(' ', '-')}"
            f"-{peso.group(1).strip().replace(' ', '-')}"
            f"-{italico.group(1) if italico else 'normal'}"
            f"-{subset}.woff2"
        )
        arquivo = DESTINO / nome
        if not arquivo.exists():
            dados = baixar(remota)
            arquivo.write_bytes(dados)
            total_bytes += len(dados)
            baixados += 1
        else:
            total_bytes += arquivo.stat().st_size

        local = bloco.replace(remota, f"assets/fontes/{nome}")
        saida.append(f"/* {subset} */\n{local}")

    if baixados == 0 and not any(CSS_SAIDA.exists() for _ in [0]):
        print("nenhum arquivo de fonte foi baixado", file=sys.stderr)
        return 1

    CSS_SAIDA.write_text("\n\n".join(saida) + "\n", encoding="utf-8")

    # Auto-checagem: as duas familias precisam estar no CSS gerado.
    gerado = CSS_SAIDA.read_text(encoding="utf-8")
    faltando = [f.split(":")[0] for f in FAMILIAS if f"'{f.split(':')[0]}'" not in gerado]
    if faltando:
        print(f"fonte(s) ausente(s) no CSS: {faltando}", file=sys.stderr)
        return 1

    print(f"{baixados} arquivo(s) novo(s), {total_bytes / 1024:.0f} KB no total")
    print(f"css: {CSS_SAIDA.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
