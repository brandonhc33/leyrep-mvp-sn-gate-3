"""El cliente externo no ejecuta la tabla de casos contra un servicio ajeno."""

import pytest
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.testclient import TestClient

from servicio.main import app
from verificacion.cliente_externo import ServicioAjeno, comprobar_servicio


def ajeno(respuesta):
    otro = FastAPI()
    otro.add_api_route("/salud", lambda: respuesta)
    return TestClient(otro)


def test_acepta_a_este_servicio():
    with TestClient(app) as cliente:
        datos = comprobar_servicio(cliente)
    assert datos["estado"] == "ok"
    assert datos["modelo_activo"] == "simulado"


def test_rechaza_un_programa_sin_ruta_de_salud():
    with pytest.raises(ServicioAjeno, match="estado 404"):
        comprobar_servicio(TestClient(FastAPI()))


def test_rechaza_una_salud_que_no_es_json():
    with pytest.raises(ServicioAjeno, match="objeto JSON"):
        comprobar_servicio(ajeno(HTMLResponse("<h1>ok</h1>")))


def test_rechaza_una_salud_de_otro_servicio():
    with pytest.raises(ServicioAjeno, match="modelo_activo"):
        comprobar_servicio(ajeno(JSONResponse({"estado": "ok"})))


def test_rechaza_a_este_servicio_si_no_esta_sano():
    cuerpo = {"estado": "error", "entorno": "x", "modelo": "sin clave", "modelo_activo": "ninguno"}
    with pytest.raises(ServicioAjeno, match="estado «error»"):
        comprobar_servicio(ajeno(JSONResponse(cuerpo)))
