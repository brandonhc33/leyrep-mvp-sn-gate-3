"""Ejecuta contra el servicio los criterios de aceptación que se comprueban por HTTP.

Usa el cliente de pruebas de FastAPI, que llama a la aplicación sin servidor.

    python -m verificacion.verificar_servicio
"""

from fastapi.testclient import TestClient

from servicio.main import app

cliente = TestClient(app)
PREGUNTA = "¿Qué es un productor de un producto prioritario?"
MODELOS = ("Consulta", "Respuesta", "Fuente", "EstadoProducto", "Salud", "ErrorRespuesta")


def esquema():
    return cliente.get("/openapi.json").json()


def consultar(pregunta):
    return cliente.post("/consultas", json={"pregunta": pregunta})


def normas_citadas(pregunta):
    return sorted({f["norma"] for f in consultar(pregunta).json()["fuentes"]})


def docs_navegables():
    r = cliente.get("/docs")
    if r.status_code != 200:
        return False, f"/docs responde {r.status_code}"
    return True, f"rutas documentadas: {sorted(esquema()['paths'])}"


def campos_documentados():
    esquemas = esquema()["components"]["schemas"]
    sin = [
        f"{nombre}.{campo}"
        for nombre in MODELOS
        for campo, datos in esquemas[nombre]["properties"].items()
        if "description" not in datos
    ]
    if sin:
        return False, f"sin descripción: {sin}"
    return True, "todos los campos tienen descripción"


def ca_01():
    r = consultar(PREGUNTA)
    ok = r.status_code == 200 and set(r.json()) == {"respuesta", "fuentes", "traza_id"}
    return ok, f"estado {r.status_code}, campos {sorted(r.json())}"


def ca_02():
    fuentes = consultar(PREGUNTA).json()["fuentes"]
    citadas = sorted({(f["norma"], f["articulo"]) for f in fuentes})
    return ("Ley 20.920", "3") in citadas, f"fuentes: {citadas}"


def ca_03():
    envases = normas_citadas("¿Qué es un envase domiciliario?")
    neumaticos = normas_citadas("¿Qué metas de recolección tienen los neumáticos?")
    ok = "DS 12/2020" in envases and "DS 8/2019" in neumaticos
    return ok, f"envases: {envases}; neumáticos: {neumaticos}"


def ca_04():
    datos = consultar("¿Cuál es el sueldo mínimo en Chile?").json()
    ok = datos["fuentes"] == [] and "No encuentro esa información" in datos["respuesta"]
    return ok, f"fuentes: {datos['fuentes']}; respuesta: {datos['respuesta']}"


def ca_05():
    existe = cliente.get("/estado/aceites-lubricantes")
    falta = cliente.get("/estado/producto-inexistente")
    ok = (
        existe.status_code == 200
        and all(existe.json().get(c) for c in ("estado", "fecha", "enlace"))
        and falta.status_code == 404
        and falta.json()["codigo"] == "no_encontrado"
    )
    return ok, f"existente: {existe.status_code}; inexistente: {falta.status_code}"


COMPROBACIONES = [
    ("DOC-1", "documentación en /docs", docs_navegables),
    ("DOC-2", "campos documentados", campos_documentados),
    ("CA-01", "JSON con respuesta, fuentes y traza_id", ca_01),
    ("CA-02", "fuente Ley 20.920, artículo 3", ca_02),
    ("CA-03", "fuentes DS 12/2020 y DS 8/2019", ca_03),
    ("CA-04", "sin cobertura: no inventa ni cita", ca_04),
    ("CA-05", "estado de un producto y 404 del inexistente", ca_05),
]


def ejecutar(comprobaciones):
    cumplidas = 0
    for id_, descripcion, prueba in comprobaciones:
        try:
            ok, evidencia = prueba()
        except Exception as error:
            ok = False
            evidencia = f"error: {type(error).__name__}({error})"
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return cumplidas == len(comprobaciones)


if __name__ == "__main__":
    import logging

    # Los eventos de cada consulta no son parte del informe de esta comprobación.
    logging.getLogger("servicio.consultas").handlers = []
    raise SystemExit(0 if ejecutar(COMPROBACIONES) else 1)
