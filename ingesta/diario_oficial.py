"""Lectura de un decreto publicado en el Diario Oficial, por posición de línea.

Los PDF del Diario Oficial comparten diagramación: el cuerpo va entre el
encabezado y el pie de cada página, la primera línea de un párrafo empieza más
adentro que las siguientes y los títulos van centrados.
"""

import re
from pathlib import Path
from typing import Any

import pymupdf

# Posiciones en puntos: fuera de esta franja solo hay encabezado y pie de página.
CUERPO_DESDE, CUERPO_HASTA = 60, 850
# Margen de una línea que continúa: 85; primera línea de un párrafo: 108; título: centrado.
INICIO_PARRAFO, INICIO_TITULO = 100, 112

Linea = tuple[int, float, str]
Parrafo = tuple[set[int], bool, str]


def leer_pdf(pdf: Path) -> list[list[tuple[float, float, str]]]:
    """(margen, altura, texto) de cada línea de cada página."""
    with pymupdf.open(pdf) as documento:
        return [
            [
                (linea["bbox"][0], linea["bbox"][1], "".join(s["text"] for s in linea["spans"]))
                for bloque in pagina.get_text("dict")["blocks"]
                for linea in bloque.get("lines", [])
            ]
            for pagina in documento
        ]


def leer_lineas(paginas: list[list[tuple[float, float, str]]]) -> list[Linea]:
    """(página, margen, texto) de cada línea del cuerpo."""
    return [
        (numero, x, limpio)
        for numero, lineas in enumerate(paginas, start=1)
        for x, y, texto in lineas
        if CUERPO_DESDE < y < CUERPO_HASTA and (limpio := re.sub(r"\s+", " ", texto).strip())
    ]


def reunir_parrafos(lineas: list[Linea]) -> list[Parrafo]:
    """(páginas, es título, texto). Un párrafo puede seguir en otra página."""
    parrafos: list[Parrafo] = []
    for numero, margen, texto in lineas:
        titulo = margen >= INICIO_TITULO
        if parrafos and not titulo and not parrafos[-1][1] and margen < INICIO_PARRAFO:
            paginas, _, previo = parrafos[-1]
            parrafos[-1] = (paginas | {numero}, False, f"{previo} {texto}")
        else:
            parrafos.append(({numero}, titulo, texto))
    return parrafos


def texto_de_tabla(tabla: dict[str, Any]) -> str:
    """Cada fila se entiende sola: un corte del texto no la separa de sus columnas."""
    paginas = "página " if len(tabla["paginas"]) == 1 else "páginas "
    paginas += " y ".join(str(p) for p in tabla["paginas"])
    filas = [tabla["fila"].format(*fila) for fila in tabla["filas"]]
    return "\n".join([f"[Tabla transcrita de la imagen, {paginas}] {tabla['titulo']}:", *filas])


def separar_articulos(
    parrafos: list[Parrafo],
    patron: re.Pattern[str],
    transitorios: tuple[str, ...],
    tablas: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Un artículo empieza donde `patron` coincide y termina en el siguiente o en un título."""
    articulos: list[dict[str, Any]] = []
    actual: dict[str, Any] | None = None
    pendientes = {t["articulo"]: t for t in tablas or []}
    for paginas, titulo, texto in parrafos:
        if titulo or texto.startswith("Anótese, tómese razón"):
            actual = None
            continue
        encontrado = patron.match(texto)
        if encontrado:
            numero = encontrado[1]
            transitorio = numero in transitorios
            actual = {
                "id": f"transitorio-{numero}" if transitorio else f"articulo-{numero}",
                "numero": numero,
                "referencia": f"Artículo {numero}" + (" transitorio" if transitorio else ""),
                "paginas": [],
                "partes": [],
            }
            articulos.append(actual)
        if actual is None:
            continue
        actual["partes"].append(texto)
        actual["paginas"] = sorted({*actual["paginas"], *paginas})
        tabla = pendientes.get(actual["numero"])
        if tabla and texto.endswith(tabla["despues_de"]):
            actual["partes"].append(texto_de_tabla(tabla))
            actual["paginas"] = sorted({*actual["paginas"], *tabla["paginas"]})
            del pendientes[actual["numero"]]
    if pendientes:
        raise ValueError(f"No se encontró dónde insertar las tablas: {sorted(pendientes)}.")
    return articulos


def texto_corrido(parrafos: list[Parrafo]) -> str:
    return "\n\n".join(texto for _, _, texto in parrafos) + "\n"
