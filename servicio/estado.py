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
# «Pila» también significa montón: en «una pila de neumáticos» no nombra el producto.
MONTON = {"pila", "pilas"}
# Productos prioritarios que no están en el registro porque sus decretos de metas
# están indexados (DS 8/2019 y DS 12/2020): «una pila de neumáticos» habla de ellos.
CON_DECRETO_INDEXADO = ("neumatico", "neumaticos", "envase", "envases", "embalaje", "embalajes")
ARTICULO = r"(?:(?:el|la|los|las|un|una|unos|unas|sus)\s+)?"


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


def _productos() -> list[str]:
    """Los nombres de todos los productos prioritarios, normalizados."""
    alias = [_normalizar(a) for datos in cargar().values() for a in datos["alias"]]
    return alias + list(CON_DECRETO_INDEXADO)


def _es_monton_de_otro_producto(texto: str, fin: int) -> bool:
    """Si tras la palabra viene «de» y otro producto, como en «una pila de neumáticos»."""
    m = re.match(rf"\s+de\s+{ARTICULO}", texto[fin:])
    if not m:
        return False
    resto = texto[fin + m.end() :]
    return any(re.match(rf"{re.escape(nombre)}\b", resto) for nombre in _productos())


def detectar(pregunta: str) -> str | None:
    """El producto del registro que la pregunta nombra, si nombra alguno.

    Si nombra dos, gana el primero del archivo. Una palabra de MONTON no cuenta
    cuando la sigue otro producto: «una pila de neumáticos» no habla de pilas.
    """
    texto = _normalizar(pregunta)
    for id_producto, datos in cargar().items():
        for alias in datos["alias"]:
            normalizado = _normalizar(alias)
            for m in re.finditer(rf"\b{re.escape(normalizado)}\b", texto):
                if normalizado in MONTON and _es_monton_de_otro_producto(texto, m.end()):
                    continue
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
