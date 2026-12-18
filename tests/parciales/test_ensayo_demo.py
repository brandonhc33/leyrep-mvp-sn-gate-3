"""El ensayo de la demo: qué pasa, qué falla y qué no se le entrega al servicio."""

import pytest

from verificacion import ensayo_demo as e

PASO_SIN_MODELO = next(p for p in e.PASOS if p["servidor"] == "sin_modelo")
PASO_LIMITACION = next(p for p in e.PASOS if p.get("no_contiene"))


def texto_que_cumple(paso):
    return " ".join(paso["contiene"])


def test_los_pasos_estan_completos_y_en_orden():
    assert [p["id"] for p in e.PASOS] == [f"PASO-{n}" for n in range(1, len(e.PASOS) + 1)]
    for paso in e.PASOS:
        assert paso["servidor"] in e.PUERTOS
        assert paso["dices"] and paso["contiene"] and paso["titulo"]


def test_si_el_servicio_no_arranca_ningun_paso_pasa_en_vacio():
    resultados, _, _ = e.ensayar({"con_modelo": None, "sin_modelo": None})
    assert len(resultados) == len(e.PASOS)
    assert not any(ok for _, _, ok, _ in resultados)


def test_un_paso_con_la_respuesta_esperada_pasa():
    for paso in e.PASOS:
        ok, evidencia = e.evaluar(paso, paso["estado"], texto_que_cumple(paso), 0.1)
        assert ok, f"{paso['id']}: {evidencia}"


def test_un_estado_distinto_falla():
    ok, evidencia = e.evaluar(PASO_SIN_MODELO, 200, texto_que_cumple(PASO_SIN_MODELO), 0.1)
    assert not ok
    assert "estado 200 y se esperaba 503" in evidencia


def test_un_texto_ausente_falla():
    ok, evidencia = e.evaluar(PASO_SIN_MODELO, 503, '{"codigo":"otro"}', 0.1)
    assert not ok
    assert "no contiene" in evidencia


def test_la_limitacion_falla_si_el_servicio_ya_se_abstiene():
    """Si un cambio arregla la limitación, el ensayo avisa: la demo y el guion mienten."""
    texto = texto_que_cumple(PASO_LIMITACION) + " No encuentro esa información"
    ok, evidencia = e.evaluar(PASO_LIMITACION, 200, texto, 0.1)
    assert not ok
    assert "contiene No encuentro" in evidencia


def test_una_respuesta_lenta_falla():
    paso = e.PASOS[0]
    ok, evidencia = e.evaluar(paso, paso["estado"], texto_que_cumple(paso), 2.5)
    assert not ok
    assert "tardó 2.5 s" in evidencia


def test_hablar_mas_de_la_cuenta_no_cabe():
    ok, _ = e.tiempo(habla=70, servicio=0.0)
    assert not ok
    ok, _ = e.tiempo(habla=40, servicio=0.0)
    assert ok


def test_lo_que_se_dice_cabe_en_la_demo():
    habla = sum(e.segundos_de_habla(p) for p in e.PASOS)
    ok, evidencia = e.tiempo(habla, servicio=0.0)
    assert ok, evidencia


def test_la_copia_sin_modelo_no_recibe_la_clave(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "una-clave-de-prueba")
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    monkeypatch.setenv("MODELO", "simulado")
    entorno = e.entorno_del_servicio("sin_modelo")
    assert entorno["MODELO"] == "real"
    assert "GEMINI_API_KEY" not in entorno
    assert "PERMITIR_RESPALDO" not in entorno


def test_la_copia_con_modelo_usa_el_simulado(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("GEMINI_API_KEY", "una-clave-de-prueba")
    entorno = e.entorno_del_servicio("con_modelo")
    assert entorno["MODELO"] == "simulado"
    assert "GEMINI_API_KEY" not in entorno


def test_la_traza_no_cambia_el_respaldo():
    uno = e.normalizar('{"respuesta":"No encuentro","fuentes":[],"traza_id":"traza-1"}')
    otro = e.normalizar('{"respuesta":"No encuentro","fuentes":[],"traza_id":"traza-2"}')
    assert uno == otro
    assert "traza-1" not in uno


def test_el_puerto_se_elige_sin_tocar_8000_ni_8001():
    assert set(e.puertos(e.PUERTO_BASE).values()).isdisjoint({8000, 8001})
    assert e.puertos(9000) == {"con_modelo": 9000, "sin_modelo": 9001}
    assert e.puerto_pedido(["--puerto", "9000"]) == 9000
    assert e.puerto_pedido([]) == e.PUERTO_BASE
    with pytest.raises(ValueError):
        e.puerto_pedido(["--puerto"])


def test_el_respaldo_tiene_los_pasos_de_la_demo():
    texto = e.RESPALDO.read_text(encoding="utf-8")
    for paso in e.PASOS:
        assert f"## {paso['id']} {paso['titulo']}\n" in texto
        assert paso["dices"] in texto
    assert "AIza" not in texto
