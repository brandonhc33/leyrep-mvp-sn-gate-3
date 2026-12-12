"""Registros: una traza por consulta y ninguna línea con el contenido de la pregunta."""

import io
import json

import pytest

from servicio import logica, trazas

PREGUNTA = "¿Qué obligaciones tiene un gestor de residuos según la ley?"


@pytest.fixture
def registro():
    destino = io.StringIO()
    anterior = list(trazas.logger.handlers)
    trazas.configurar(destino)
    yield destino
    trazas.logger.handlers = anterior


def _eventos(registro):
    return [json.loads(linea) for linea in registro.getvalue().splitlines()]


def test_todos_los_eventos_de_una_consulta_comparten_la_traza(registro):
    resultado = logica.responder(PREGUNTA)
    assert {e["traza_id"] for e in _eventos(registro)} == {resultado["traza_id"]}


def test_ninguna_linea_contiene_la_pregunta_ni_la_respuesta(registro):
    resultado = logica.responder(PREGUNTA)
    texto = registro.getvalue()
    assert PREGUNTA not in texto and "gestor" not in texto
    assert resultado["respuesta"][:40] not in texto


def test_un_campo_que_no_esta_en_la_lista_se_rechaza():
    with pytest.raises(ValueError, match="Campo no permitido"):
        trazas.registrar_evento("consulta_recibida", pregunta=PREGUNTA)


def test_un_evento_desconocido_se_rechaza():
    with pytest.raises(ValueError, match="Evento no previsto"):
        trazas.registrar_evento("evento_nuevo")


def test_cada_consulta_tiene_una_traza_distinta():
    assert logica.responder(PREGUNTA)["traza_id"] != logica.responder(PREGUNTA)["traza_id"]


def test_contrato_de_los_eventos(registro):
    logica.responder(PREGUNTA)
    eventos = _eventos(registro)
    assert [e["evento"] for e in eventos][0] == "consulta_recibida"
    assert [e["evento"] for e in eventos][-1] == "respuesta_entregada"
    assert all({"ts", "nivel", "evento", "traza_id"} <= set(e) for e in eventos)
