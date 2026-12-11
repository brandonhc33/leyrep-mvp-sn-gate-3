"""Sirve la página y reenvía cada pregunta a la API. No guarda ni registra preguntas.

La pregunta viaja en el cuerpo de un POST y no en la dirección, para que no quede
escrita en el registro de accesos del servidor.
"""

import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, Field

PAGINA = (Path(__file__).parent / "pagina.html").read_text(encoding="utf-8")
ESPERA_SEGUNDOS = 40

app = FastAPI(title="Interfaz del asistente de la Ley REP", version="0.1.0")


class Pregunta(BaseModel):
    model_config = ConfigDict(extra="forbid")

    # La API valida el contenido; aquí solo se limita el tamaño de lo que se reenvía.
    pregunta: str = Field(max_length=2000)


def api_url() -> str:
    return os.environ.get("API_URL", "").strip() or "http://api:8000"


def pedir_a_la_api(metodo: str, ruta: str, cuerpo: dict | None = None) -> tuple[int, Any]:
    """(estado, JSON) de la API. Lanza OSError si no se la puede contactar."""
    datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
    peticion = urllib.request.Request(
        api_url() + ruta,
        data=datos,
        method=metodo,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(peticion, timeout=ESPERA_SEGUNDOS) as respuesta:
            return respuesta.status, json.loads(respuesta.read())
    except urllib.error.HTTPError as error:
        return error.code, json.loads(error.read())


def error(codigo: str, mensaje: str) -> JSONResponse:
    return JSONResponse({"codigo": codigo, "mensaje": mensaje}, status_code=502)


@app.exception_handler(RequestValidationError)
async def entrada_invalida(request, exc: RequestValidationError) -> JSONResponse:
    """El mismo formato de error que la API: nombra el campo y la regla, sin copiar el valor."""
    campos = []
    for e in exc.errors():
        partes = [p for p in e["loc"][1:] if isinstance(p, str)]
        campos.append({"campo": ".".join(partes) or "cuerpo", "problema": e["msg"]})
    cuerpo = {
        "codigo": "entrada_invalida",
        "mensaje": "La petición no cumple el formato esperado.",
        "campos": campos,
    }
    return JSONResponse(cuerpo, status_code=422)


@app.get("/", response_class=HTMLResponse)
def inicio() -> str:
    return PAGINA


@app.get("/salud")
def salud() -> dict[str, str]:
    """La salud de la interfaz, sin consultar a la API: cada servicio responde por sí mismo."""
    return {"estado": "ok", "api": api_url()}


@app.post("/preguntar")
def preguntar(pregunta: Pregunta) -> JSONResponse:
    """Reenvía la pregunta a POST /consultas y devuelve la respuesta de la API tal cual."""
    try:
        estado, cuerpo = pedir_a_la_api("POST", "/consultas", {"pregunta": pregunta.pregunta})
    except OSError:
        return error("api_no_disponible", "No se pudo contactar a la API.")
    except ValueError:
        return error("respuesta_invalida", "La API respondió algo que no es JSON.")
    return JSONResponse(cuerpo, status_code=estado)
