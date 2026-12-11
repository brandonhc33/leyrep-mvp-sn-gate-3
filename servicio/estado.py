"""Registro de estado de los productos prioritarios sin metas exigibles.

Son hechos breves escritos por una persona, con la fecha y el enlace del acto oficial.
El servicio los entrega tal cual: el modelo no deduce si una norma está vigente.
"""

import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Any

from servicio.config import RAIZ

RUTA = RAIZ / "datos" / "estado_productos.json"
CAMPOS = ("nombre", "estado", "fecha", "fuente", "enlace", "revisado")


def _normalizar(texto: str) -> str:
    sin_tildes = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in sin_tildes if not unicodedata.combining(c))


@lru_cache(maxsize=1)
def cargar(ruta: Path = RUTA) -> dict[str, dict[str, Any]]:
    productos = json.loads(ruta.read_text(encoding="utf-8"))["productos"]
    for id_producto, datos in productos.items():
        faltan = [c for c in (*CAMPOS, "alias") if not datos.get(c)]
        if faltan:
            raise ValueError(f"Al producto {id_producto} le faltan campos: {faltan}.")
    return productos


def buscar(id_producto: str) -> dict[str, Any] | None:
    """Los datos públicos de un producto, o None si no está en el registro."""
    datos = cargar().get(id_producto)
    if datos is None:
        return None
    return {"producto": id_producto, **{c: datos[c] for c in CAMPOS}}


def detectar(pregunta: str) -> str | None:
    """El producto del registro que la pregunta nombra, si nombra alguno."""
    texto = _normalizar(pregunta)
    for id_producto, datos in cargar().items():
        for alias in datos["alias"]:
            if re.search(rf"\b{re.escape(_normalizar(alias))}\b", texto):
                return id_producto
    return None


def responder(id_producto: str) -> dict[str, Any]:
    """La respuesta de una consulta sobre un producto del registro, con su fuente."""
    datos = buscar(id_producto)
    if datos is None:
        raise KeyError(id_producto)
    texto = (
        f"{datos['nombre']}: {datos['estado']} [1]\n\n"
        f"Es un resumen del registro de estado del servicio, revisado el {datos['revisado']}. "
        "No reemplaza la lectura del acto oficial."
    )
    fuente = {"cita": 1, "norma": datos["fuente"], "articulo": None, "enlace": datos["enlace"]}
    return {"respuesta": texto, "fuentes": [fuente]}
