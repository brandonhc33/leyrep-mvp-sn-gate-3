"""Registro de estado: datos completos, detección del producto y respuesta con fuente."""

import re

from servicio import estado

FECHA = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def test_detecta_el_producto_con_tildes_y_en_singular():
    assert estado.detectar("¿Qué pasa con una batería de auto?") == "baterias"
    assert estado.detectar("¿Hay metas para ACEITES LUBRICANTES?") == "aceites-lubricantes"


def test_detecta_pilas_y_aparatos_electricos():
    assert estado.detectar("¿Qué metas tienen las pilas?") == "pilas"
    aee = "aparatos-electricos-y-electronicos"
    assert estado.detectar("¿Los aparatos eléctricos y electrónicos tienen decreto?") == aee
    assert estado.detectar("¿Qué pasa con los paneles fotovoltaicos?") == aee
    assert estado.detectar("¿Quién recicla los RAEE?") == aee


def test_no_confunde_palabras_parecidas():
    assert estado.detectar("¿Se pueden apilar los neumáticos fuera de uso?") is None
    assert estado.detectar("¿Qué es un envase domiciliario?") is None


def test_pila_como_monton_de_otro_producto_no_es_el_producto():
    # Defecto que encontró el escenario MP-13 de la matriz de pruebas.
    assert estado.detectar("¿Qué hago con una pila de neumáticos fuera de uso?") is None
    assert estado.detectar("Tengo pilas de envases vacíos, ¿quién los retira?") is None
    assert estado.detectar("¿Quién retira una pila de baterías usadas?") == "baterias"


def test_las_pilas_siguen_siendo_pilas():
    assert estado.detectar("¿Dónde boto una pila de botón?") == "pilas"
    assert estado.detectar("¿Qué metas tienen las pilas de litio?") == "pilas"
    assert estado.detectar("Tengo una pila de neumáticos y otra pila usada") == "pilas"


def test_pilas_y_aparatos_citan_el_decreto_y_la_fecha_de_sus_metas():
    for id_producto in ("pilas", "aparatos-electricos-y-electronicos"):
        resultado = estado.responder(id_producto)
        assert "7 de mayo de 2028" in resultado["respuesta"], id_producto
        assert resultado["fuentes"][0]["norma"].startswith("DS 22/2025"), id_producto


def test_un_producto_que_no_esta_devuelve_none():
    assert estado.buscar("producto-inexistente") is None


def test_la_respuesta_cita_el_acto_y_avisa_que_es_un_resumen():
    resultado = estado.responder("textiles")
    assert "[1]" in resultado["respuesta"] and "No reemplaza" in resultado["respuesta"]
    assert resultado["fuentes"][0]["norma"].startswith("Res. Ex. 6.792/2026")
    assert resultado["fuentes"][0]["articulo"] is None


def test_cada_producto_tiene_fechas_y_un_enlace_oficial():
    for id_producto in estado.cargar():
        datos = estado.buscar(id_producto)
        assert FECHA.match(datos["fecha"]) and FECHA.match(datos["revisado"]), id_producto
        assert datos["enlace"].startswith("https://www.diariooficial.interior.gob.cl/"), id_producto


def test_contrato_de_buscar():
    datos = estado.buscar("aceites-lubricantes")
    assert set(datos) == {"producto", "nombre", "estado", "fecha", "fuente", "enlace", "revisado"}
