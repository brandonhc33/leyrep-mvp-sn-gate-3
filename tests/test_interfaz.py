"""La interfaz sirve la página y reenvía la pregunta a la API sin cambiar la respuesta."""

import re

import pytest
from fastapi.testclient import TestClient

from interfaz import main

cliente = TestClient(main.app)
RESPUESTA = {
    "respuesta": "Texto [1]",
    "fuentes": [{"cita": 1, "norma": "Ley 20.920", "articulo": "3", "enlace": "https://x"}],
    "traza_id": "traza-1",
}


@pytest.fixture
def api(monkeypatch):
    """Reemplaza la llamada a la API y guarda lo que la interfaz le envió."""
    llamadas = []

    def doble(resultado):
        def pedir(metodo, ruta, cuerpo=None):
            llamadas.append((metodo, ruta, cuerpo))
            if isinstance(resultado, Exception):
                raise resultado
            return resultado

        monkeypatch.setattr(main, "pedir_a_la_api", pedir)
        return llamadas

    return doble


def test_la_pagina_tiene_el_formulario_y_no_trae_recursos_de_fuera():
    r = cliente.get("/")
    assert r.status_code == 200 and 'id="formulario"' in r.text
    assert "<script src" not in r.text and "<link" not in r.text


def test_la_pagina_muestra_la_respuesta_como_texto_y_no_como_html():
    pagina = cliente.get("/").text
    assert "innerHTML" not in pagina and "textContent" in pagina


def test_reenvia_la_pregunta_a_consultas_y_devuelve_la_respuesta_tal_cual(api):
    llamadas = api((200, RESPUESTA))
    r = cliente.post("/preguntar", json={"pregunta": "¿Qué es un productor?"})
    assert r.status_code == 200 and r.json() == RESPUESTA
    assert llamadas == [("POST", "/consultas", {"pregunta": "¿Qué es un productor?"})]


def test_conserva_el_estado_y_el_cuerpo_de_un_error_de_la_api(api):
    error = {"codigo": "entrada_invalida", "mensaje": "La petición no cumple el formato."}
    api((422, error))
    r = cliente.post("/preguntar", json={"pregunta": ""})
    assert r.status_code == 422 and r.json() == error


def test_si_la_api_no_responde_devuelve_502_sin_detalles_internos(api):
    api(ConnectionRefusedError("http://api:8000 rechazó la conexión"))
    r = cliente.post("/preguntar", json={"pregunta": "¿Qué es un productor?"})
    assert r.status_code == 502
    assert r.json() == {"codigo": "api_no_disponible", "mensaje": "No se pudo contactar a la API."}


def test_la_pregunta_no_viaja_en_la_direccion():
    assert cliente.get("/preguntar", params={"texto": "hola"}).status_code == 405


def test_la_salud_no_depende_de_la_api(api):
    llamadas = api(ConnectionRefusedError())
    assert cliente.get("/salud").json()["estado"] == "ok"
    assert llamadas == []


def test_contrato_de_la_interfaz_con_la_api(monkeypatch):
    """La dirección de la API sale de API_URL; vacía o ausente, es la de la composición."""
    monkeypatch.setenv("API_URL", "http://otra:9000")
    assert main.api_url() == "http://otra:9000"
    monkeypatch.setenv("API_URL", "")
    assert main.api_url() == "http://api:8000"


def test_una_entrada_invalida_usa_el_formato_de_error_de_la_api_y_no_repite_el_texto(api):
    llamadas = api((200, RESPUESTA))
    r = cliente.post("/preguntar", json={"pregunta": "z" * 2001})
    assert r.status_code == 422
    assert r.json()["codigo"] == "entrada_invalida"
    assert r.json()["campos"] == [
        {"campo": "pregunta", "problema": "String should have at most 2000 characters"}
    ]
    assert "zzz" not in r.text
    assert llamadas == []


def test_las_firmas_llevan_a_leyrep_y_a_brandonhc_en_otra_pestana():
    pagina = cliente.get("/").text
    for sitio in ("https://leyrep.cl", "https://brandonhc.cl"):
        enlace = re.search(rf'<a [^>]*href="{re.escape(sitio)}"[^>]*>', pagina)
        assert enlace, f"falta el enlace a {sitio}"
        # Otra pestaña, sin darle al sitio acceso a la página del chat.
        assert 'target="_blank"' in enlace[0] and 'rel="noopener noreferrer"' in enlace[0]
