"""Empaquetar y ejecutar: solo se entrega una respuesta que cita fragmentos del contexto."""

import pytest

from servicio import cadena
from tests.parciales.dobles import BuscadorFijo, ModeloFijo, fragmento, recuperado


def _buscador():
    return BuscadorFijo([(fragmento(1), 0.3), (fragmento(2, norma="DS 12/2020"), 0.4)])


def _fragmentos():
    # Escritos a mano, para probar `empaquetar` sin depender de `recuperar`.
    return [recuperado(1), recuperado(2, norma="DS 12/2020")]


def test_entrega_solo_las_fuentes_citadas():
    resultado = cadena.empaquetar("El productor es quien enajena [2].", _fragmentos())
    assert [f["norma"] for f in resultado["fuentes"]] == ["DS 12/2020"]


def test_sin_citas_se_abstiene():
    resultado = cadena.empaquetar("El productor es quien enajena.", _fragmentos())
    assert resultado == {"respuesta": cadena.SIN_INFORMACION, "fuentes": []}


def test_una_cita_que_no_esta_en_el_contexto_bloquea_la_respuesta():
    resultado = cadena.empaquetar("Dice esto [1] y esto otro [7].", _fragmentos())
    assert resultado == {"respuesta": cadena.SIN_INFORMACION, "fuentes": []}


def test_sin_contexto_no_se_llama_al_modelo():
    modelo = ModeloFijo("Respuesta [1].")
    resultado = cadena.ejecutar("pregunta", modelo, BuscadorFijo([(fragmento(1), 0.95)]))
    assert modelo.llamadas == 0
    assert resultado == {"respuesta": cadena.SIN_INFORMACION, "fuentes": []}


def test_una_respuesta_vacia_del_modelo_es_un_error():
    with pytest.raises(ValueError):
        cadena.ejecutar("pregunta", ModeloFijo("   "), _buscador())


def test_el_modelo_recibe_la_pregunta_y_el_contexto():
    modelo = ModeloFijo("Respuesta [1].")
    cadena.ejecutar("¿Qué es un gestor?", modelo, _buscador())
    assert "¿Qué es un gestor?" in modelo.prompts[0].usuario
    assert "Texto del fragmento 1." in modelo.prompts[0].usuario


def test_contrato_de_ejecutar():
    resultado = cadena.ejecutar("pregunta", ModeloFijo("Respuesta [1]."), _buscador())
    assert set(resultado) == {"respuesta", "fuentes"}
    assert set(resultado["fuentes"][0]) == {"cita", "norma", "articulo", "enlace"}
