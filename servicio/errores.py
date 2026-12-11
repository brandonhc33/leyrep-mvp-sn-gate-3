"""Un único formato de error: código estable, mensaje legible y, si aplica, campos."""

import logging

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from servicio.contratos import ContratoIncumplido
from servicio.modelos import ModeloNoDisponible
from servicio.normas.indice import IndiceNoDisponible

logger = logging.getLogger("servicio")
CODIGOS = {404: "no_encontrado", 405: "metodo_no_permitido"}
MENSAJES = {
    "Not Found": "La ruta no existe.",
    "Method Not Allowed": "La ruta no admite ese método.",
}


def error(estado: int, codigo: str, mensaje: str, **extra) -> JSONResponse:
    return JSONResponse(status_code=estado, content={"codigo": codigo, "mensaje": mensaje, **extra})


async def entrada_invalida(request, exc: RequestValidationError) -> JSONResponse:
    """Nombra el campo y la regla, sin copiar el valor recibido."""
    campos = []
    for e in exc.errors():
        partes = [p for p in e["loc"][1:] if isinstance(p, str)]
        campos.append({"campo": ".".join(partes) or "cuerpo", "problema": e["msg"]})
    return error(
        422, "entrada_invalida", "La petición no cumple el formato esperado.", campos=campos
    )


async def error_http(request, exc: StarletteHTTPException) -> JSONResponse:
    codigo = CODIGOS.get(exc.status_code, f"http_{exc.status_code}")
    detalle = str(exc.detail)
    return error(exc.status_code, codigo, MENSAJES.get(detalle, detalle))


async def modelo_no_disponible(request, exc: ModeloNoDisponible) -> JSONResponse:
    return error(503, "modelo_no_disponible", f"El modelo no está disponible: {exc}.")


async def indice_no_disponible(request, exc: IndiceNoDisponible) -> JSONResponse:
    return error(503, "indice_no_disponible", f"El índice de normas no está disponible: {exc}.")


async def error_interno(request, exc: Exception) -> JSONResponse:
    """El detalle queda en el registro del servidor; el cliente recibe un mensaje genérico."""
    # Un contrato incumplido se escribe completo: no lleva valores. Lo demás, solo el tipo.
    detalle = str(exc) if isinstance(exc, ContratoIncumplido) else type(exc).__name__
    logger.error("error interno en %s %s: %s", request.method, request.url.path, detalle)
    return error(500, "error_interno", "Ocurrió un error inesperado.")


def registrar(app) -> None:
    app.add_exception_handler(RequestValidationError, entrada_invalida)
    app.add_exception_handler(StarletteHTTPException, error_http)
    app.add_exception_handler(ModeloNoDisponible, modelo_no_disponible)
    app.add_exception_handler(IndiceNoDisponible, indice_no_disponible)
    app.add_exception_handler(Exception, error_interno)
