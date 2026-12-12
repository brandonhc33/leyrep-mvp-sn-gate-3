"""La configuración: valores por omisión, variables vacías y una clave que no se filtra."""

import pytest

from servicio import config


def test_entorno_por_omision_es_desarrollo(monkeypatch):
    monkeypatch.delenv("ENTORNO", raising=False)
    assert config.entorno() == "desarrollo"


def test_entorno_toma_el_valor_de_la_variable(monkeypatch):
    monkeypatch.setenv("ENTORNO", "produccion")
    assert config.entorno() == "produccion"


def test_una_variable_vacia_vale_lo_mismo_que_una_ausente(monkeypatch):
    for nombre in ("ENTORNO", "MODELO", "MODELO_GEMINI", "DIRECTORIO_INDICE"):
        monkeypatch.setenv(nombre, "  ")
    assert config.entorno() == "desarrollo"
    assert config.modelo_pedido() == "simulado"
    assert config.nombre_modelo_real() == "gemini-3.5-flash-lite"
    assert config.directorio_indice() == config.RAIZ / "indice_normas"


def test_el_modelo_pedido_no_distingue_mayusculas(monkeypatch):
    monkeypatch.setenv("MODELO", " Real ")
    assert config.modelo_pedido() == "real"


def test_sin_clave_el_modelo_no_esta_configurado(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert config.modelo_configurado() is False


def test_clave_vacia_cuenta_como_ausente(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "   ")
    assert config.modelo_configurado() is False


def test_sin_clave_pedirla_falla_nombrando_la_variable(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(config.ConfiguracionIncompleta, match="GEMINI_API_KEY"):
        config.clave_modelo()


def test_contrato_la_clave_es_un_texto_y_no_se_filtra_al_error(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-prueba")
    assert isinstance(config.clave_modelo(), str)
    assert config.modelo_configurado() is True
    monkeypatch.delenv("GEMINI_API_KEY")
    with pytest.raises(config.ConfiguracionIncompleta) as error:
        config.clave_modelo()
    assert "clave-de-prueba" not in str(error.value)


def test_las_pruebas_no_llaman_al_modelo_real_sin_clave_y_sin_pedirlo(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("PROBAR_MODELO_REAL", "1")
    assert config.modelo_real_en_pruebas() is False
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-prueba")
    assert config.modelo_real_en_pruebas() is True
    monkeypatch.setenv("PROBAR_MODELO_REAL", "0")
    assert config.modelo_real_en_pruebas() is False
