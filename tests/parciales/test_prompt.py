"""Construir el prompt: el contexto y la pregunta viajan delimitados, como datos."""

import json
import re

from servicio import cadena
from tests.parciales.dobles import recuperado


def _fragmentos():
    # Escritos a mano: si `recuperar` se rompe, estas pruebas no fallan por arrastre.
    return [recuperado(1), recuperado(2)]


def _contexto(prompt):
    return json.loads(re.search(r"<contexto_json>\n(.*?)\n</contexto_json>", prompt.usuario, re.DOTALL)[1])


def test_el_contexto_es_json_con_una_entrada_por_fragmento():
    prompt = cadena.construir_prompt("¿Qué es un residuo?", _fragmentos())
    assert [f["cita"] for f in _contexto(prompt)] == [1, 2]


def test_la_pregunta_va_delimitada_y_fuera_de_las_instrucciones():
    prompt = cadena.construir_prompt("¿Qué es un residuo?", _fragmentos())
    assert "<pregunta>\n¿Qué es un residuo?\n</pregunta>" in prompt.usuario
    assert "¿Qué es un residuo?" not in prompt.sistema


def test_el_contexto_no_lleva_datos_internos():
    prompt = cadena.construir_prompt("¿Qué es un residuo?", _fragmentos())
    assert all(set(f) == {"cita", "norma", "articulo", "texto"} for f in _contexto(prompt))


def test_las_instrucciones_exigen_citar_y_usar_solo_el_contexto():
    assert "Usa SOLO el contexto" in cadena.INSTRUCCIONES
    assert "[1]" in cadena.INSTRUCCIONES


def test_contrato_de_construir_prompt():
    prompt = cadena.construir_prompt("¿Qué es un residuo?", _fragmentos())
    assert isinstance(prompt, cadena.Prompt)
    assert isinstance(prompt.sistema, str) and isinstance(prompt.usuario, str)
