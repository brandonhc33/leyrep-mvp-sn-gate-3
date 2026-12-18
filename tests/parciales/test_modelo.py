"""Los modelos: el simulado cita lo que recibe, y la elección falla a la vista."""

import json
import re

import pytest

from servicio import cadena, modelos
from tests.parciales.dobles import recuperado


def _prompt(cantidad=5):
    """Un prompt escrito a mano, con la forma que entrega `construir_prompt`."""
    contexto = [
        {c: recuperado(n)[c] for c in ("cita", "norma", "articulo", "texto")}
        for n in range(1, cantidad + 1)
    ]
    usuario = (
        f"<contexto_json>\n{json.dumps(contexto, ensure_ascii=False, indent=2)}\n</contexto_json>\n"
        "<pregunta>\npregunta\n</pregunta>"
    )
    return cadena.Prompt(sistema="instrucciones", usuario=usuario)


def test_por_omision_atiende_el_modelo_simulado():
    assert modelos.elegir_modelo().nombre == "simulado"


def test_modelo_real_sin_clave_falla_a_la_vista(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(modelos.ModeloNoDisponible, match="GEMINI_API_KEY"):
        modelos.elegir_modelo()


def test_un_valor_desconocido_de_modelo_no_se_adivina(monkeypatch):
    monkeypatch.setenv("MODELO", "otro")
    with pytest.raises(modelos.ModeloNoDisponible):
        modelos.elegir_modelo()


def _real_con_razonamiento(monkeypatch, nivel):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-prueba")
    monkeypatch.setenv("RAZONAMIENTO_GEMINI", nivel)


def test_un_nivel_de_razonamiento_desconocido_falla_a_la_vista(monkeypatch):
    _real_con_razonamiento(monkeypatch, "muchisimo")
    with pytest.raises(modelos.ModeloNoDisponible, match="RAZONAMIENTO_GEMINI"):
        modelos.elegir_modelo()


def test_cambiar_el_razonamiento_cambia_el_modelo_que_atiende(monkeypatch):
    _real_con_razonamiento(monkeypatch, "medium")
    medio = modelos.elegir_modelo()
    assert medio.razonamiento == "medium"
    assert modelos.elegir_modelo() is medio
    monkeypatch.setenv("RAZONAMIENTO_GEMINI", "")
    assert modelos.elegir_modelo().razonamiento == ""


class _ConectorFalso:
    """Guarda con qué se creó el conector de Gemini, sin llamar a la red."""

    creado_con: dict = {}

    def __init__(self, **opciones):
        _ConectorFalso.creado_con = opciones

    def invoke(self, mensajes):
        return type("Mensaje", (), {"text": "respuesta"})()


@pytest.mark.parametrize("nivel, enviado", [("medium", {"reasoning_effort": "medium"}), ("", {})])
def test_el_nivel_de_razonamiento_solo_se_envia_si_se_pidio(monkeypatch, nivel, enviado):
    import langchain_google_genai

    monkeypatch.setattr(langchain_google_genai, "ChatGoogleGenerativeAI", _ConectorFalso)
    modelo = modelos.ModeloGemini("gemini-de-prueba", "clave-de-prueba", nivel)
    assert modelo.generar(_prompt()) == "respuesta"
    opciones = _ConectorFalso.creado_con
    assert {k: v for k, v in opciones.items() if k == "reasoning_effort"} == enviado
    assert opciones["model"] == "gemini-de-prueba"


def test_el_simulado_solo_cita_numeros_del_contexto():
    texto = modelos.ModeloSimulado().generar(_prompt(cantidad=2))
    assert {int(n) for n in re.findall(r"\[(\d+)\]", texto)} == {1, 2}


def test_el_simulado_rechaza_un_prompt_sin_contexto():
    with pytest.raises(ValueError):
        modelos.ModeloSimulado().generar(cadena.Prompt(sistema="", usuario="sin contexto"))


def test_contrato_de_los_modelos():
    modelo = modelos.elegir_modelo()
    assert isinstance(modelo.nombre, str) and modelo.nombre
    assert isinstance(modelo.generar(_prompt()), str)


def test_el_simulado_cita_todos_los_fragmentos_que_recibe():
    # Un modelo real lee todo el contexto: el simulado no debe ignorar una parte.
    texto = modelos.ModeloSimulado().generar(_prompt(cantidad=5))
    assert {int(n) for n in re.findall(r"\[(\d+)\]", texto)} == {1, 2, 3, 4, 5}


def test_el_simulado_no_parte_una_cifra_al_recortar():
    from servicio.modelos import recortar

    texto = "papel y cartón " + "x" * 180 + " 45 %"
    # El límite cae entre el 4 y el 5: sin cortar en un espacio, quedaría «4».
    limite = texto.index("45") + 1
    recortado = recortar(texto, limite)
    assert recortado == texto[: texto.index(" 45")]
    assert recortar(texto, limite + 1).endswith(" 45")
    assert recortar("corto", 198) == "corto"
