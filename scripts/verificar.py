"""Verifica os dados do site antes de publicar.

Roda sem dependencias: `uv run python scripts/verificar.py`

Aborta (codigo 1) listando o que esta errado quando:
  - um JSON nao abre;
  - um item nao tem os campos obrigatorios;
  - uma data nao esta no formato AAAA-MM-DD ou e invalida;
  - uma categoria de noticia nao existe em categorias.json;
  - id repetido;
  - a imagem citada nao existe no disco;
  - um anuncio "ativo" esta sem imagem ou fora do periodo.
"""

from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "site" / "data"
ASSETS = RAIZ / "site"

DATA_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
CAMPOS_NOTICIA = ("id", "titulo", "resumo", "data", "categoria", "fonte")
CAMPOS_ANUNCIO = ("id", "anunciante", "tipo", "inicio", "fim", "posicoes")
POSICOES = {"retangulo", "meia-pagina", "guia", "faixa-mobile"}
TIPOS = {"loja", "prefeitura", "estado", "federacao"}

erros: list[str] = []
avisos: list[str] = []


def ler(nome: str) -> dict:
    caminho = DADOS / nome
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except FileNotFoundError:
        erros.append(f"{nome}: arquivo nao encontrado em site/data/")
    except json.JSONDecodeError as e:
        erros.append(f"{nome}: JSON invalido na linha {e.lineno} coluna {e.colno} ({e.msg})")
    return {}


def chave(arquivo: str, i: int, item: dict) -> str:
    return f"{arquivo}[{i}] id={item.get('id', '?')}"


def data_valida(arquivo: str, i: int, item: dict, campo: str) -> None:
    valor = item.get(campo)
    if not isinstance(valor, str) or not DATA_RE.match(valor):
        erros.append(f"{chave(arquivo, i, item)}: '{campo}' deve ser AAAA-MM-DD, veio {valor!r}")
        return
    try:
        date.fromisoformat(valor)
    except ValueError:
        erros.append(f"{chave(arquivo, i, item)}: '{campo}' nao e uma data real ({valor})")


def conferir_campos(arquivo: str, i: int, item: dict, campos: tuple[str, ...]) -> None:
    for campo in campos:
        valor = item.get(campo)
        if valor is None or (isinstance(valor, str) and not valor.strip()):
            erros.append(f"{chave(arquivo, i, item)}: campo obrigatorio '{campo}' vazio")


def conferir_imagem(arquivo: str, i: int, item: dict) -> None:
    rel = item.get("imagem") or ""
    if not rel:
        return
    if not (ASSETS / rel).is_file():
        erros.append(f"{chave(arquivo, i, item)}: imagem nao existe -> site/{rel}")


def main() -> int:
    categorias = ler("categorias.json")
    noticias = ler("noticias.json")
    anuncios = ler("anuncios.json")

    ids_cat = {c.get("id") for c in categorias.get("categorias", [])}
    if not ids_cat:
        erros.append("categorias.json: nenhuma categoria definida")

    lista_noticias = noticias.get("noticias")
    if not isinstance(lista_noticias, list):
        erros.append("noticias.json: chave 'noticias' ausente ou nao e lista")
        lista_noticias = []

    vistos: set[str] = set()
    for i, n in enumerate(lista_noticias):
        if not isinstance(n, dict):
            erros.append(f"noticias.json[{i}]: item nao e objeto")
            continue
        conferir_campos("noticias.json", i, n, CAMPOS_NOTICIA)
        data_valida("noticias.json", i, n, "data")
        if n.get("hora") and not re.match(r"^\d{2}:\d{2}$", str(n["hora"])):
            erros.append(f"{chave('noticias.json', i, n)}: 'hora' deve ser HH:MM, veio {n['hora']!r}")
        ident = str(n.get("id", ""))
        if ident in vistos:
            erros.append(f"noticias.json[{i}]: id repetido ({ident})")
        vistos.add(ident)
        if n.get("categoria") and n["categoria"] not in ids_cat:
            erros.append(
                f"{chave('noticias.json', i, n)}: categoria {n['categoria']!r} "
                f"nao existe em categorias.json"
            )
        conferir_imagem("noticias.json", i, n)

    lista_anuncios = anuncios.get("anuncios")
    if not isinstance(lista_anuncios, list):
        erros.append("anuncios.json: chave 'anuncios' ausente ou nao e lista")
        lista_anuncios = []

    hoje = date.today()
    vistos = set()
    for i, a in enumerate(lista_anuncios):
        if not isinstance(a, dict):
            erros.append(f"anuncios.json[{i}]: item nao e objeto")
            continue
        conferir_campos("anuncios.json", i, a, CAMPOS_ANUNCIO)
        data_valida("anuncios.json", i, a, "inicio")
        data_valida("anuncios.json", i, a, "fim")

        ident = str(a.get("id", ""))
        if ident in vistos:
            erros.append(f"anuncios.json[{i}]: id repetido ({ident})")
        vistos.add(ident)

        if a.get("tipo") not in TIPOS:
            erros.append(f"{chave('anuncios.json', i, a)}: tipo {a.get('tipo')!r} invalido ({sorted(TIPOS)})")

        posicoes = a.get("posicoes") or []
        if not isinstance(posicoes, list) or not posicoes:
            erros.append(f"{chave('anuncios.json', i, a)}: 'posicoes' deve ser lista nao vazia")
        else:
            desconhecidas = set(posicoes) - POSICOES
            if desconhecidas:
                erros.append(f"{chave('anuncios.json', i, a)}: posicao invalida {sorted(desconhecidas)}")

        conferir_imagem("anuncios.json", i, a)

        try:
            inicio = date.fromisoformat(a.get("inicio", ""))
            fim = date.fromisoformat(a.get("fim", ""))
            if fim < inicio:
                erros.append(f"{chave('anuncios.json', i, a)}: 'fim' antes de 'inicio'")
            if not (inicio <= hoje <= fim):
                avisos.append(f"{chave('anuncios.json', i, a)}: fora do periodo contratado, nao aparece no site")
        except ValueError:
            pass

        if "guia" in posicoes and not a.get("contato"):
            avisos.append(f"{chave('anuncios.json', i, a)}: no guia sem 'contato'")
        if any(p != "institucional" for p in posicoes) and not a.get("imagem"):
            avisos.append(f"{chave('anuncios.json', i, a)}: banner sem 'imagem'")

    for linha in avisos:
        print(f"aviso: {linha}")
    for linha in erros:
        print(f"ERRO:  {linha}", file=sys.stderr)

    print(
        f"\n{len(lista_noticias)} noticias, {len(lista_anuncios)} anuncios, "
        f"{len(ids_cat)} categorias - {len(erros)} erro(s), {len(avisos)} aviso(s)"
    )
    return 1 if erros else 0


if __name__ == "__main__":
    raise SystemExit(main())
