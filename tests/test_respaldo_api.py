"""El respaldo se ve: la salud dice quién atiende y, sin permiso, el servicio falla a la vista."""

import pytest
from fastapi.testclient import TestClient

from servicio.main import app

cliente = TestClient(app, raise_server_exceptions=False)
PREGUNTA = {"pregunta": "¿Qué es un productor de un producto prioritario?"}


@pytest.fixture
def pedir_real_sin_clave(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("PERMITIR_RESPALDO", raising=False)
    return monkeypatch


def test_salud_marca_el_respaldo_cuando_atiende(pedir_real_sin_clave):
    pedir_real_sin_clave.setenv("PERMITIR_RESPALDO", "1")
    r = cliente.get("/salud")
    assert r.status_code == 200
    assert r.json()["modelo_activo"] == "respaldo" and r.json()["modelo"] == "sin clave"


def test_salud_falla_con_503_si_no_hay_modelo_ni_permiso(pedir_real_sin_clave):
    r = cliente.get("/salud")
    assert r.status_code == 503
    assert r.json()["modelo_activo"] == "ninguno" and "GEMINI_API_KEY" in r.json()["motivo"]


def test_consultar_sin_modelo_ni_permiso_responde_503_claro(pedir_real_sin_clave):
    r = cliente.post("/consultas", json=PREGUNTA)
    assert r.status_code == 503 and r.json()["codigo"] == "modelo_no_disponible"


def test_con_respaldo_la_consulta_responde_con_el_indice_local(pedir_real_sin_clave):
    pedir_real_sin_clave.setenv("PERMITIR_RESPALDO", "1")
    r = cliente.post("/consultas", json=PREGUNTA)
    assert r.status_code == 200
    assert ("Ley 20.920", "3") in {(f["norma"], f["articulo"]) for f in r.json()["fuentes"]}
