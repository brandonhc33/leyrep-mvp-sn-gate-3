"""El respaldo del modelo: mismo contrato que las otras implementaciones y se activa a propósito.

Que se vea en `/salud` y en las respuestas se prueba por HTTP en `tests/test_respaldo_api.py`.
"""

import json
import re

import pytest

from servicio import cadena, config, modelos
from tests.parciales.dobles import recuperado


def _prompt(cantidad=2):
    contexto = [
        {c: recuperado(n)[c] for c in ("cita", "norma", "articulo", "texto")}
        for n in range(1, cantidad + 1)
    ]
    usuario = (
        f"<contexto_json>\n{json.dumps(contexto, ensure_ascii=False, indent=2)}\n</contexto_json>\n"
        "<pregunta>\n¿Qué dice el artículo 3?\n</pregunta>"
    )
    return cadena.Prompt(sistema=cadena.INSTRUCCIONES, usuario=usuario)


@pytest.fixture
def pedir_real_sin_clave(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("PERMITIR_RESPALDO", raising=False)
    return monkeypatch


# --- Elección del modelo ---


def test_por_omision_el_respaldo_esta_apagado(monkeypatch):
    monkeypatch.delenv("PERMITIR_RESPALDO", raising=False)
    assert config.respaldo_permitido() is False


def test_modelo_real_sin_clave_y_sin_permiso_falla_a_la_vista(pedir_real_sin_clave):
    with pytest.raises(modelos.ModeloNoDisponible, match="GEMINI_API_KEY"):
        modelos.elegir_modelo()


def test_el_respaldo_solo_entra_si_alguien_lo_permite(pedir_real_sin_clave):
    pedir_real_sin_clave.setenv("PERMITIR_RESPALDO", "1")
    assert modelos.elegir_modelo().nombre == "respaldo"


@pytest.mark.parametrize("valor", ["0", "", "si", "true", "2"])
def test_solo_el_valor_1_permite_el_respaldo(pedir_real_sin_clave, valor):
    pedir_real_sin_clave.setenv("PERMITIR_RESPALDO", valor)
    with pytest.raises(modelos.ModeloNoDisponible):
        modelos.elegir_modelo()


def test_permitir_el_respaldo_no_afecta_si_no_se_pide_el_real(monkeypatch):
    monkeypatch.delenv("MODELO", raising=False)
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    assert modelos.elegir_modelo().nombre == "simulado"


def test_con_clave_atiende_el_real_aunque_el_respaldo_este_permitido(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-prueba")
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    elegido = modelos.elegir_modelo()
    assert isinstance(elegido, modelos.ModeloGemini)
    assert elegido.nombre == config.nombre_modelo_real()


def test_un_valor_desconocido_de_modelo_no_cae_en_el_respaldo(monkeypatch):
    monkeypatch.setenv("MODELO", "otro")
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    with pytest.raises(modelos.ModeloNoDisponible):
        modelos.elegir_modelo()


# --- Contrato: las mismas pruebas para cada implementación ---


def implementaciones():
    return [
        pytest.param("simulado", id="simulado"),
        pytest.param("respaldo", id="respaldo"),
        pytest.param("real", id="real"),
    ]


@pytest.fixture
def modelo(request):
    if request.param == "simulado":
        return modelos.ModeloSimulado()
    if request.param == "respaldo":
        return modelos.ModeloRespaldo()
    # El modelo real usa la red y la cuota de la clave: solo se prueba si alguien lo pide.
    if not config.modelo_real_en_pruebas():
        pytest.skip("modelo real sin probar: necesita GEMINI_API_KEY y PROBAR_MODELO_REAL=1")
    return modelos.ModeloGemini(config.nombre_modelo_real(), config.clave_modelo())


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_devuelve_un_texto_con_contenido(modelo):
    texto = modelo.generar(_prompt())
    assert isinstance(texto, str) and texto.strip()


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_solo_cita_numeros_del_contexto(modelo):
    texto = modelo.generar(_prompt(cantidad=2))
    assert {int(n) for n in re.findall(r"\[(\d+)\]", texto)} <= {1, 2}


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_tiene_un_nombre_que_se_puede_mostrar(modelo):
    assert isinstance(modelo.nombre, str) and 0 < len(modelo.nombre) <= 80
