"""Con el modelo real pedido y sin clave, o sin cuota, el servicio falla a la vista con un 503."""

import pytest
from fastapi.testclient import TestClient

from servicio.main import app

cliente = TestClient(app, raise_server_exceptions=False)


@pytest.fixture
def modelo_real_sin_clave(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)


def test_la_salud_declara_que_ningun_modelo_atiende(modelo_real_sin_clave):
    r = cliente.get("/salud")
    assert r.status_code == 503
    assert r.json()["modelo_activo"] == "ninguno" and r.json()["estado"] == "error"


def test_la_consulta_responde_503_con_el_formato_comun(modelo_real_sin_clave):
    r = cliente.post("/consultas", json={"pregunta": "¿Qué es un envase domiciliario?"})
    assert r.status_code == 503
    assert r.json()["codigo"] == "modelo_no_disponible"


def test_el_registro_de_estado_no_depende_del_modelo(modelo_real_sin_clave):
    assert cliente.get("/estado/textiles").status_code == 200


def test_un_error_interno_no_revela_el_detalle(monkeypatch):
    def fallar(pregunta):
        raise RuntimeError("detalle interno que no debe salir")

    monkeypatch.setattr("servicio.logica.responder", fallar)
    r = cliente.post("/consultas", json={"pregunta": "¿Qué es un envase domiciliario?"})
    assert r.status_code == 500
    assert r.json() == {"codigo": "error_interno", "mensaje": "Ocurrió un error inesperado."}


def test_sin_cuota_de_gemini_responde_503_y_lo_dice(monkeypatch):
    # Con el modelo real, 10 consultas seguidas agotaron la cuota y la API daba 500.
    def sin_cuota(pregunta, modelo, buscador):
        raise RuntimeError("429 RESOURCE_EXHAUSTED. Quota exceeded. Please retry in 30s.")

    monkeypatch.setattr("servicio.cadena.ejecutar", sin_cuota)
    r = cliente.post("/consultas", json={"pregunta": "¿Qué es un envase domiciliario?"})
    assert r.status_code == 503
    assert r.json()["codigo"] == "modelo_no_disponible"
    assert "cuota" in r.json()["mensaje"] and "RESOURCE_EXHAUSTED" not in r.json()["mensaje"]


@pytest.mark.parametrize(
    "falla, dice",
    [
        # Con gemini-3.5-flash, la matriz de pruebas recibió 500 por estas dos.
        (RuntimeError("504 DEADLINE_EXCEEDED. Deadline expired before operation could complete."), "a tiempo"),
        (TimeoutError("The read operation timed out"), "a tiempo"),
        (RuntimeError("503 UNAVAILABLE. This model is currently experiencing high demand."), "alta demanda"),
    ],
    ids=["504", "tiempo", "503"],
)
def test_una_demora_o_la_demanda_de_gemini_responden_503_y_lo_dicen(monkeypatch, falla, dice):
    def fallar(pregunta, modelo, buscador):
        raise falla

    monkeypatch.setattr("servicio.cadena.ejecutar", fallar)
    r = cliente.post("/consultas", json={"pregunta": "¿Qué es un envase domiciliario?"})
    assert r.status_code == 503
    assert r.json()["codigo"] == "modelo_no_disponible"
    assert dice in r.json()["mensaje"]
    assert "DEADLINE" not in r.json()["mensaje"] and "UNAVAILABLE" not in r.json()["mensaje"]


def test_otro_error_sigue_siendo_interno(monkeypatch):
    def fallar(pregunta, modelo, buscador):
        raise ValueError("503 en otro contexto, sin la palabra que lo marca")

    monkeypatch.setattr("servicio.cadena.ejecutar", fallar)
    r = cliente.post("/consultas", json={"pregunta": "¿Qué es un envase domiciliario?"})
    assert r.status_code == 500
