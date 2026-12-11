"""Tabla de casos de la API: cada caso es una petición con su expectativa.

La usan tres ejecuciones distintas: pytest desde dentro (`tests/test_api.py`), el
cliente externo contra el servicio en marcha y el registro de pruebas. «contiene» es
un fragmento estable de la respuesta, no su redacción completa.
"""

PREGUNTA_LEY = "¿Qué es un productor de un producto prioritario?"
LARGA = "a" * 501

CASOS = [
    {"id": "V-01", "descripcion": "CA-01 y CA-02: consulta con respuesta en la Ley 20.920",
     "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": PREGUNTA_LEY},
     "estado": 200, "contiene": '"norma":"Ley 20.920","articulo":"3"'},
    {"id": "V-02", "descripcion": "CA-03: consulta con respuesta en el DS 12/2020",
     "metodo": "POST", "ruta": "/consultas",
     "json": {"pregunta": "¿Qué es un envase domiciliario?"},
     "estado": 200, "contiene": '"norma":"DS 12/2020"'},
    {"id": "V-03", "descripcion": "CA-04: consulta que las normas no cubren",
     "metodo": "POST", "ruta": "/consultas",
     "json": {"pregunta": "¿Cuál es el sueldo mínimo en Chile?"},
     "estado": 200, "contiene": '"fuentes":[]'},
    {"id": "V-04", "descripcion": "CA-05: estado de un producto del registro",
     "metodo": "GET", "ruta": "/estado/aceites-lubricantes",
     "estado": 200, "contiene": '"enlace":"https://www.diariooficial.interior.gob.cl/'},
    {"id": "V-05", "descripcion": "consulta sobre un producto del registro de estado",
     "metodo": "POST", "ruta": "/consultas",
     "json": {"pregunta": "¿Qué metas tienen las baterías?"},
     "estado": 200, "contiene": "Res. Ex. 821/2026"},
    {"id": "V-06", "descripcion": "pregunta con espacios sobrantes, que se recortan",
     "metodo": "POST", "ruta": "/consultas",
     "json": {"pregunta": "   ¿Qué es un envase domiciliario?   "},
     "estado": 200, "contiene": '"norma":"DS 12/2020"'},
    {"id": "V-07", "descripcion": "comprobación de salud",
     "metodo": "GET", "ruta": "/salud",
     "estado": 200, "contiene": '"estado":"ok"'},
    {"id": "V-08", "descripcion": "CA-03: consulta con respuesta en el DS 8/2019",
     "metodo": "POST", "ruta": "/consultas",
     "json": {"pregunta": "¿Qué metas de recolección tienen los neumáticos?"},
     "estado": 200, "contiene": '"norma":"DS 8/2019"'},
    {"id": "I-01", "descripcion": "falta el campo pregunta",
     "metodo": "POST", "ruta": "/consultas", "json": {},
     "estado": 422, "contiene": "Field required"},
    {"id": "I-02", "descripcion": "pregunta vacía",
     "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": ""},
     "estado": 422, "contiene": "at least 3 characters"},
    {"id": "I-03", "descripcion": "pregunta solo con espacios",
     "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": "   "},
     "estado": 422, "contiene": "at least 3 characters"},
    {"id": "I-04", "descripcion": "pregunta de 501 caracteres",
     "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": LARGA},
     "estado": 422, "contiene": "at most 500 characters"},
    {"id": "I-05", "descripcion": "pregunta con tipo incorrecto",
     "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": 123},
     "estado": 422, "contiene": "valid string"},
    {"id": "I-06", "descripcion": "cuerpo que no es JSON válido",
     "metodo": "POST", "ruta": "/consultas", "contenido": '{"pregunta": ',
     "estado": 422, "contiene": "JSON decode error"},
    {"id": "I-07", "descripcion": "campo que el contrato no admite",
     "metodo": "POST", "ruta": "/consultas",
     "json": {"pregunta": PREGUNTA_LEY, "modelo": "real"},
     "estado": 422, "contiene": "Extra inputs are not permitted"},
    {"id": "I-08", "descripcion": "identificador de producto mal formado",
     "metodo": "GET", "ruta": "/estado/ABC",
     "estado": 422, "contiene": '"campo":"producto"'},
    {"id": "I-09", "descripcion": "CA-05: producto que no está en el registro",
     "metodo": "GET", "ruta": "/estado/producto-inexistente",
     "estado": 404, "contiene": '"codigo":"no_encontrado"'},
    {"id": "I-10", "descripcion": "método no permitido en consultas",
     "metodo": "GET", "ruta": "/consultas",
     "estado": 405, "contiene": "metodo_no_permitido"},
    {"id": "I-11", "descripcion": "método no permitido en estado",
     "metodo": "DELETE", "ruta": "/estado/textiles",
     "estado": 405, "contiene": "metodo_no_permitido"},
    {"id": "I-12", "descripcion": "ruta que no existe",
     "metodo": "GET", "ruta": "/ruta-inexistente",
     "estado": 404, "contiene": "no_encontrado"},
]


def ejecutar_caso(cliente, caso):
    """Envía el caso con cualquier cliente que tenga .request()."""
    if "contenido" in caso:
        r = cliente.request(
            caso["metodo"],
            caso["ruta"],
            content=caso["contenido"],
            headers={"Content-Type": "application/json"},
        )
    else:
        r = cliente.request(caso["metodo"], caso["ruta"], json=caso.get("json"))
    ok = r.status_code == caso["estado"] and caso["contiene"] in r.text
    return ok, r.status_code, r.text
