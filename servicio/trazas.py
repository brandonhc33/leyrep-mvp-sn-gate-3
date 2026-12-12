"""Eventos JSON unidos por un identificador de traza, sin contenido de la consulta.

El registro acepta una lista cerrada de eventos y campos. Un campo nuevo con la
pregunta, la respuesta o un fragmento falla en las pruebas en vez de terminar en un
archivo.
"""

import contextvars
import json
import logging
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from typing import Any, TextIO

NOMBRE = "servicio.consultas"
logger = logging.getLogger(NOMBRE)

_traza: contextvars.ContextVar[str | None] = contextvars.ContextVar("traza_id", default=None)

EVENTOS = frozenset({
    "consulta_recibida",
    "consulta_rechazada",
    "fragmentos_recuperados",
    "modelo_respondio",
    "respuesta_bloqueada",
    "respuesta_entregada",
    "consulta_con_error",
})

# Solo conteos, tiempos y valores de listas propias. Nunca la pregunta, la respuesta,
# el texto de un fragmento ni el mensaje de una excepción.
CAMPOS: dict[str, type | tuple[type, ...]] = {
    "pregunta_len": int,
    "respuesta_len": int,
    "n_fragmentos": int,
    "n_descartados": int,
    "n_fuentes": int,
    "n_citas": int,
    "ruta": str,
    "modelo": str,
    "motivo": str,
    "etapa": str,
    "tipo_error": str,
    "ms": (int, float),
}
LARGO_MAXIMO_TEXTO = 80


class FormatoJSON(logging.Formatter):
    """Una línea JSON por evento. Omite a propósito el texto de las excepciones."""

    def format(self, record: logging.LogRecord) -> str:
        datos = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(timespec="milliseconds"),
            "nivel": record.levelname,
            "evento": record.getMessage(),
            "traza_id": getattr(record, "traza_id", None),
            **getattr(record, "campos", {}),
        }
        return json.dumps(datos, ensure_ascii=False)


def configurar(destino: TextIO, nivel: int = logging.INFO) -> logging.Handler:
    """Envía los eventos a un destino y reemplaza el anterior, para no duplicar líneas."""
    manejador = logging.StreamHandler(destino)
    manejador.setFormatter(FormatoJSON())
    logger.handlers = [manejador]
    logger.setLevel(nivel)
    logger.propagate = False
    return manejador


def traza_actual() -> str | None:
    return _traza.get()


@contextmanager
def nueva_traza() -> Iterator[str]:
    """Abre una traza propia; al salir restaura la anterior, incluso si hubo un error."""
    traza_id = "traza-" + uuid.uuid4().hex
    ficha = _traza.set(traza_id)
    try:
        yield traza_id
    finally:
        _traza.reset(ficha)


def _validar(evento: str, campos: dict[str, Any]) -> None:
    if evento not in EVENTOS:
        raise ValueError(f"Evento no previsto: {evento}.")
    for nombre, valor in campos.items():
        tipos = CAMPOS.get(nombre)
        if tipos is None:
            # No incluir el valor: podría ser justo el contenido que no se debe registrar.
            raise ValueError(f"Campo no permitido en los registros: {nombre}.")
        if not isinstance(valor, tipos) or isinstance(valor, bool):
            raise ValueError(f"Tipo no permitido en el campo {nombre}.")
        if isinstance(valor, str) and len(valor) > LARGO_MAXIMO_TEXTO:
            raise ValueError(f"Texto demasiado largo en el campo {nombre}.")


def registrar_evento(evento: str, nivel: int = logging.INFO, **campos: Any) -> dict[str, Any]:
    _validar(evento, campos)
    registro = {"evento": evento, "traza_id": traza_actual(), **campos}
    logger.log(nivel, "%s", evento, extra={"traza_id": registro["traza_id"], "campos": campos})
    return registro
