"""Normas disponibles y normas activas: solo las segundas entran al índice.

Una norma está disponible cuando su texto está en `datos/normas/`. Está activa cuando
`datos/normas_activas.json` la nombra con la huella del texto que una persona revisó.
Si el texto cambia después, la huella deja de coincidir y el índice no se construye.
"""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from servicio.config import RAIZ

RUTA_ACTIVAS = RAIZ / "datos" / "normas_activas.json"


@dataclass(frozen=True)
class Norma:
    id: str
    nombre: str
    archivo: str


@dataclass(frozen=True)
class Articulo:
    """Un artículo de una norma, con los datos que permiten citarlo."""

    id: str
    norma: str
    documento: str
    referencia: str
    texto: str
    version: str
    url: str
    sha256_pdf: str


NORMAS = {
    n.id: n
    for n in (
        Norma("ley-20920", "Ley 20.920", "datos/normas/ley_20920/ley_20920.json"),
        Norma("ds-12-2020", "DS 12/2020", "datos/normas/ds_12_2020/ds_12_2020.json"),
        Norma("ds-8-2019", "DS 8/2019", "datos/normas/ds_8_2019/ds_8_2019.json"),
    )
}


def buscar_norma(id_norma: str) -> Norma:
    if id_norma not in NORMAS:
        raise ValueError(f"Norma no disponible: {id_norma}. Usa {', '.join(NORMAS)}.")
    return NORMAS[id_norma]


def cargar_articulos(id_norma: str, raiz: Path = RAIZ) -> list[Articulo]:
    norma = buscar_norma(id_norma)
    datos = json.loads((raiz / norma.archivo).read_text(encoding="utf-8"))
    return [
        Articulo(
            id=f["id_fragmento"],
            norma=norma.id,
            documento=norma.nombre,
            referencia=f["referencia"],
            texto=f["texto"],
            version=f["version_documento"],
            url=f["url"],
            sha256_pdf=f["sha256_pdf"],
        )
        for f in datos["fragmentos"]
    ]


def leer_activas(ruta: Path = RUTA_ACTIVAS) -> dict[str, dict[str, Any]]:
    datos = json.loads(ruta.read_text(encoding="utf-8"))["normas"]
    for id_norma, norma in datos.items():
        buscar_norma(id_norma)
        if not isinstance(norma.get("huella"), str):
            raise ValueError(f"La norma activa {id_norma} no declara una huella.")
    return datos
