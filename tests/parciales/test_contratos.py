"""Los contratos en las fronteras: quien entrega otra forma queda nombrado, sin valores."""

import pytest

from servicio import cadena, logica
from servicio.contratos import (
    ContratoIncumplido,
    FragmentoRecuperado,
    RespuestaEmpaquetada,
    exigir,
)
from tests.parciales.dobles import BuscadorFijo, ModeloFijo, fragmento

RECUPERADO = {
    "cita": 1,
    "norma": "Ley 20.920",
    "articulo": "3",
    "enlace": "https://ejemplo.invalid/norma",
    "texto": "Texto.",
    "id": "prueba-1",
    "distancia": 0.3,
}


def test_lo_que_entrega_recuperar_cumple_su_contrato():
    buscador = BuscadorFijo([(fragmento(1), 0.3), (fragmento(2), 0.4)])
    exigir(list[FragmentoRecuperado], cadena.recuperar("pregunta", buscador), "recuperar")


def test_un_campo_con_otro_nombre_nombra_al_componente_y_a_los_campos():
    renombrado = {**RECUPERADO, "contenido": RECUPERADO["texto"]}
    del renombrado["texto"]
    with pytest.raises(ContratoIncumplido) as error:
        exigir(list[FragmentoRecuperado], [renombrado], "recuperar")
    mensaje = str(error.value)
    assert mensaje.startswith("recuperar no cumple su contrato")
    assert "0.texto: Field required" in mensaje
    assert "0.contenido: Extra inputs are not permitted" in mensaje


def test_el_mensaje_no_incluye_el_contenido_recibido():
    with pytest.raises(ContratoIncumplido) as error:
        exigir(list[FragmentoRecuperado], [{**RECUPERADO, "cita": "DATO-RESERVADO"}], "recuperar")
    assert "DATO-RESERVADO" not in str(error.value)


def test_un_numero_escrito_como_texto_no_se_convierte_en_silencio():
    with pytest.raises(ContratoIncumplido, match="0.cita"):
        exigir(list[FragmentoRecuperado], [{**RECUPERADO, "cita": "1"}], "recuperar")


def test_la_cadena_rechaza_un_recuperador_con_otro_contrato(monkeypatch):
    monkeypatch.setattr(cadena, "recuperar", lambda pregunta, buscador, k: [{"contenido": "x"}])
    with pytest.raises(ContratoIncumplido, match="recuperar"):
        cadena.ejecutar("pregunta", ModeloFijo("Texto [1]"), BuscadorFijo([]))


def test_la_cadena_rechaza_un_modelo_que_devuelve_un_objeto():
    buscador = BuscadorFijo([(fragmento(1), 0.3)])
    with pytest.raises(ContratoIncumplido, match="generar"):
        cadena.ejecutar("pregunta", ModeloFijo({"respuesta": "Texto [1]"}), buscador)


def test_el_registro_nombra_al_componente_que_incumplio(monkeypatch, caplog):
    monkeypatch.setattr(cadena, "recuperar", lambda pregunta, buscador, k: [{"contenido": "x"}])
    with caplog.at_level("ERROR", logger="servicio.consultas"), pytest.raises(ContratoIncumplido):
        logica.responder("¿Qué es un envase domiciliario?")
    (evento,) = [r for r in caplog.records if r.getMessage() == "consulta_con_error"]
    assert evento.campos["motivo"] == "contrato_incumplido:recuperar"


def test_contrato_de_la_salida_de_la_cadena():
    """Con respuesta o con abstención, la salida tiene la misma forma."""
    buscador = BuscadorFijo([(fragmento(1), 0.3)])
    for texto in ("Texto [1]", "Texto sin citas"):
        resultado = cadena.ejecutar("pregunta", ModeloFijo(texto), buscador)
        exigir(RespuestaEmpaquetada, resultado, "empaquetar")
    exigir(RespuestaEmpaquetada, cadena.ejecutar("p", ModeloFijo("x"), BuscadorFijo([])), "empaquetar")
