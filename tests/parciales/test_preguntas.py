"""Medición de las 24 preguntas propias (CA-11): cumple, y sus fallas son las declaradas."""

from pathlib import Path

import pytest

from verificacion import medir_preguntas as mp
from verificacion import preguntas_propias as pp


@pytest.fixture(scope="module")
def filas():
    return mp.medir()


def de(filas, id_):
    return next(f for f in filas if f["id"] == id_)


def test_son_24_preguntas_en_sus_tres_grupos():
    grupos = [p["grupo"] for p in pp.PREGUNTAS]
    assert (grupos.count(pp.UNA_NORMA), grupos.count(pp.CRUZADA), grupos.count(pp.FUERA)) == (
        12,
        4,
        8,
    )


def test_ca_11_se_cumple_con_el_modelo_simulado(filas):
    resultado = {id_: (ok, detalle) for id_, _, ok, detalle in mp.comprobaciones(filas)}
    assert all(ok for ok, _ in resultado.values()), resultado


def test_las_preguntas_que_fallan_son_las_declaradas(filas):
    ok, detalle = mp.fallas_declaradas(filas)
    assert ok, detalle


def test_una_falla_sin_declarar_hace_fallar_la_medicion(filas):
    alteradas = [{**f, "cumple": False} if f["id"] == "P-01" else f for f in filas]
    ok, detalle = mp.fallas_declaradas(alteradas)
    assert not ok and "P-01" in detalle


def test_un_articulo_que_el_contexto_no_trae_se_cuenta_como_ausente():
    contexto = [{"norma": "Ley 20.920", "articulo": "3", "texto": "Definiciones."}]
    resultado = {
        "respuesta": "Lo dice el artículo 99 [1].",
        "fuentes": [{"cita": 1, "norma": "Ley 20.920", "articulo": "99", "enlace": ""}],
    }
    assert mp.articulos_ausentes(resultado, contexto) == ["Ley 20.920 art. 99", "artículo 99"]


def test_lim_03_multa_maxima_no_trae_el_articulo_40(filas):
    """LIM-03 (P-04): con «multa máxima» ningún fragmento queda bajo el umbral.

    El artículo 40 de la Ley 20.920 trae la multa, pero la búsqueda por palabras no lo
    acerca y el servicio dice «No encuentro». Si esta prueba falla, la limitación
    cambió: actualiza docs/limitaciones.md y R-09.
    """
    fila = de(filas, "P-04")
    assert ("Ley 20.920", "40") not in fila["primeros"]
    assert fila["abstiene"]


def test_lim_05_tres_preguntas_ajenas_reciben_respuesta(filas):
    """LIM-05 (P-21, P-22 y P-24): comparten palabras con las normas y reciben fuentes.

    Si esta prueba falla, la limitación cambió: actualiza docs/limitaciones.md y R-11.
    """
    fuera = [f for f in filas if f["grupo"] == pp.FUERA]
    assert {f["id"] for f in fuera if not f["cumple"]} == {"P-21", "P-22", "P-24"}


def test_el_registro_de_la_medicion_esta_al_dia(filas):
    assert Path("docs/medicion_preguntas.md").read_text(encoding="utf-8") == mp.documento(filas)
