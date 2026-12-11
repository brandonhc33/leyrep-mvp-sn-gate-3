"""La capa HTTP: una ruta por funcionalidad, sin lógica propia."""

import logging
import sys
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import FastAPI, HTTPException, Path
from fastapi.responses import JSONResponse

from servicio import config, logica, modelos, trazas
from servicio.errores import registrar
from servicio.esquemas import Consulta, ErrorRespuesta, EstadoProducto, Respuesta, Salud

ERROR_422 = {"model": ErrorRespuesta, "description": "La petición no cumple el formato."}
ERROR_503 = {"model": ErrorRespuesta, "description": "El modelo o el índice no está disponible."}


@asynccontextmanager
async def al_arrancar(app: FastAPI):
    """Deja listo el índice antes de la primera consulta, si se puede sin clave."""
    try:
        logica.obtener_buscador(modelos.elegir_modelo().nombre)
    except Exception as error:
        # El servicio arranca igual: /salud y la primera consulta dirán qué falta.
        logging.getLogger("servicio").warning(
            "el índice no quedó listo al arrancar: %s", type(error).__name__
        )
    yield


trazas.configurar(sys.stdout)
app = FastAPI(
    title="Asistente de consulta de la Ley REP",
    version="0.1.0",
    description=(
        "Responde preguntas sobre la Ley 20.920 y sus decretos con la norma y el artículo "
        "que respaldan cada respuesta, e informa el estado de los productos sin metas exigibles."
    ),
    lifespan=al_arrancar,
)
registrar(app)


@app.get(
    "/salud",
    response_model=Salud,
    response_model_exclude_none=True,
    tags=["sistema"],
    summary="Comprobar el servicio",
    responses={503: {"model": Salud, "description": "Ningún modelo puede atender."}},
)
def salud():
    """Dice qué modelo atiende. Informa si hay clave, nunca cuál es."""
    datos = {
        "entorno": config.entorno(),
        "modelo": "configurado" if config.modelo_configurado() else "sin clave",
    }
    try:
        activo = modelos.elegir_modelo().nombre
    except modelos.ModeloNoDisponible as error:
        datos |= {"estado": "error", "modelo_activo": "ninguno", "motivo": str(error)}
        return JSONResponse(datos, status_code=503)
    return {"estado": "ok", "modelo_activo": activo, **datos}


@app.post(
    "/consultas",
    response_model=Respuesta,
    tags=["consultas"],
    summary="Consultar las normas",
    responses={422: ERROR_422, 503: ERROR_503},
)
def consultar(consulta: Consulta):
    """Devuelve la respuesta, las fuentes que cita y el identificador de traza."""
    return logica.responder(consulta.pregunta)


@app.get(
    "/estado/{producto}",
    response_model=EstadoProducto,
    tags=["estado"],
    summary="Consultar el estado normativo de un producto",
    responses={
        404: {"model": ErrorRespuesta, "description": "El producto no está en el registro."},
        422: ERROR_422,
    },
)
def consultar_estado(
    producto: Annotated[
        str,
        Path(
            pattern=r"^[a-z]+(-[a-z]+)*$",
            min_length=3,
            max_length=40,
            description="Identificador del producto, en minúsculas y con guiones.",
            examples=["aceites-lubricantes"],
        ),
    ],
):
    """Devuelve el resumen del registro de estado, con la fecha y el enlace del acto."""
    datos = logica.estado_producto(producto)
    if datos is None:
        raise HTTPException(status_code=404, detail="El producto no está en el registro de estado.")
    return datos
