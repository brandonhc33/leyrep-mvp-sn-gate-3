"""Genera docs/api.md ejecutando cada ejemplo contra la aplicación en memoria.

Uso:
    python -m verificacion.generar_api_md              # escribe docs/api.md
    python -m verificacion.generar_api_md --comprobar  # falla si no está al día

Se ejecuta desde la raíz del repositorio. No necesita el servicio en marcha, Docker
ni clave. Lo que dice cada operación (frase, reglas de cada campo, estados y campos
de la respuesta) sale del contrato de FastAPI; lo único escrito aparte son las
peticiones de verificacion/ejemplos_api.py y los productos, que salen del registro
de estado.

Las respuestas no dependen de tu equipo: se ejecutan con el modelo simulado y sin
las variables de `.env.example`, y el `traza_id`, que cambia en cada consulta, se
muestra abreviado.

Adaptado de la actividad del bloque 45.
"""

import contextlib
import io
import json
import os
import re
import sys
from pathlib import Path

from fastapi.testclient import TestClient

from servicio import estado, trazas
from servicio.main import app
from verificacion.ejemplos_api import EJEMPLOS

SALIDA = Path("docs/api.md")
BASE = "http://127.0.0.1:8000"
CORRECTA = "Respuesta correcta."
TRAZA = re.compile(r"traza-[0-9a-f]{32}")
TRAZA_ABREVIADA = "traza-…"
# Las variables que el servicio lee: el documento muestra el servicio sin ninguna.
VARIABLES = re.findall(
    r"^([A-Z][A-Z0-9_]*)=", Path(".env.example").read_text(encoding="utf-8"), re.M
)


@contextlib.contextmanager
def con_entorno(cambios=None):
    """Quita las variables del proyecto, aplica `cambios` y restaura todo al salir."""
    antes = {n: os.environ.get(n) for n in set(VARIABLES) | set(cambios or {})}
    try:
        for nombre in VARIABLES:
            os.environ.pop(nombre, None)
        for nombre, valor in (cambios or {}).items():
            if valor is None:
                os.environ.pop(nombre, None)
            else:
                os.environ[nombre] = valor
        yield
    finally:
        for nombre, valor in antes.items():
            if valor is None:
                os.environ.pop(nombre, None)
            else:
                os.environ[nombre] = valor


@contextlib.contextmanager
def sin_registros():
    """Los registros del servicio no ensucian la salida; se restauran al terminar."""
    manejadores, nivel = trazas.logger.handlers, trazas.logger.level
    trazas.configurar(io.StringIO())
    try:
        yield
    finally:
        trazas.logger.handlers, trazas.logger.level = manejadores, nivel


def regla(esquema):
    """Resume las restricciones de un campo en una frase corta."""
    partes = []
    if "minLength" in esquema and "maxLength" in esquema:
        partes.append(f"{esquema['minLength']} a {esquema['maxLength']} caracteres")
    if "pattern" in esquema:
        partes.append(f"formato `{esquema['pattern']}`")
    return ", ".join(partes) or "sin restricción"


def esquema_de(spec, ref):
    return spec["components"]["schemas"][ref.rsplit("/", 1)[1]]


def curl(ej):
    if "json" not in ej:
        return f"curl -s {BASE}{ej['ruta']}"
    cuerpo = json.dumps(ej["json"], ensure_ascii=False)
    cabecera = "" if ej.get("sin_cabecera") else '  -H "Content-Type: application/json" \\\n'
    return f"curl -s -X {ej['metodo']} {BASE}{ej['ruta']} \\\n{cabecera}  -d '{cuerpo}'"


def python(ej):
    """La misma petición en una línea de Python: sirve en Windows PowerShell."""
    metodo = ej["metodo"].lower()
    cuerpo = f", json={ej['json']!r}" if "json" in ej else ""
    modulos = "httpx2"
    if ej.get("sin_cabecera"):
        modulos, cuerpo = "httpx2, json", f", content=json.dumps({ej['json']!r})"
    return (
        f"python -c \"import {modulos}; r = httpx2.{metodo}('{BASE}{ej['ruta']}'{cuerpo}); "
        'print(r.status_code, r.json())"'
    )


def condicion(ej):
    """La frase que dice con qué variables se obtiene un ejemplo, si lleva alguna."""
    entorno = ej.get("entorno") or {}
    fijadas = [f"`{n}={v}`" for n, v in entorno.items() if v is not None]
    quitadas = [f"`{n}`" for n, v in entorno.items() if v is None]
    if not entorno:
        return []
    frase = "Se obtiene arrancando el servicio con " + " y ".join(fijadas)
    if quitadas:
        frase += " y sin " + " ni ".join(quitadas)
    return [frase + ".", ""]


def ejecutar(cliente, ej):
    with con_entorno(ej.get("entorno")):
        if ej.get("sin_cabecera"):
            # Lo que envía curl con -d y sin -H: el cuerpo, declarado como formulario.
            cuerpo = json.dumps(ej["json"]).encode("utf-8")
            formulario = {"Content-Type": "application/x-www-form-urlencoded"}
            r = cliente.request(ej["metodo"], ej["ruta"], content=cuerpo, headers=formulario)
        else:
            r = cliente.request(ej["metodo"], ej["ruta"], json=ej.get("json"))
    return r.status_code, r.json()


def ruta_de(ruta, rutas):
    """La plantilla del contrato que corresponde a una ruta: /estado/pilas va bajo /estado/{producto}."""
    for plantilla in rutas:
        patron = "^" + re.sub(r"\\\{\w+\\\}", "[^/]+", re.escape(plantilla)) + "$"
        if re.match(patron, ruta):
            return plantilla
    return ruta


def seccion_ejemplo(cliente, ej):
    codigo, cuerpo = ejecutar(cliente, ej)
    texto = TRAZA.sub(TRAZA_ABREVIADA, json.dumps(cuerpo, ensure_ascii=False, indent=2))
    return [
        f"#### {ej['id']}. {ej['titulo']}",
        "",
        *condicion(ej),
        "```bash",
        curl(ej),
        "```",
        "",
        "En Windows PowerShell, o en Python:",
        "",
        "```bash",
        python(ej),
        "```",
        "",
        f"Respuesta: estado **{codigo}**.",
        "",
        *([ej["nota"], ""] if ej.get("nota") else []),
        "```json",
        texto,
        "```",
        "",
    ]


def tabla_de_campos(titulo, esquema, con_regla=True):
    """Los campos de un esquema; la regla solo tiene sentido en lo que se envía."""
    if con_regla:
        lineas = [f"**{titulo}**", "", "| Campo | Regla | Descripción |", "| --- | --- | --- |"]
    else:
        lineas = [f"**{titulo}**", "", "| Campo | Descripción |", "| --- | --- |"]
    for nombre, e in esquema["properties"].items():
        celdas = [f"`{nombre}`", regla(e), e.get("description", "")]
        lineas.append("| " + " | ".join(celdas if con_regla else celdas[::2]) + " |")
    return lineas + [""]


def respuesta_200(spec, op):
    contenido = op["responses"].get("200", {}).get("content", {}).get("application/json", {})
    ref = contenido.get("schema", {}).get("$ref")
    return esquema_de(spec, ref) if ref else None


def datos_extra(ruta):
    """Lo que el contrato no sabe y quien usa la API necesita: qué productos hay."""
    if ruta != "/estado/{producto}":
        return []
    lineas = ["**Productos del registro**", "", "| Producto | Nombre |", "| --- | --- |"]
    for id_, datos in estado.cargar().items():
        lineas.append(f"| `{id_}` | {datos['nombre']} |")
    return lineas + [
        "",
        "Cualquier otro identificador da 404. Los envases y los neumáticos no están "
        "aquí porque sus decretos están indexados: se preguntan con `POST /consultas`.",
        "",
    ]


def seccion_operacion(cliente, spec, metodo, ruta, op):
    lineas = [f"## {metodo.upper()} {ruta}", "", op["summary"] + ".", ""]
    if op.get("description"):
        lineas += [op["description"], ""]
    for p in op.get("parameters", []):
        lineas += [
            "**Parámetro de ruta**",
            "",
            "| Nombre | Regla | Descripción |",
            "| --- | --- | --- |",
            f"| `{p['name']}` | {regla(p['schema'])} | {p.get('description') or p['schema'].get('description', '')} |",
            "",
        ]
    if "requestBody" in op:
        ref = op["requestBody"]["content"]["application/json"]["schema"]["$ref"]
        lineas += tabla_de_campos("Cuerpo (JSON)", esquema_de(spec, ref))
    lineas += ["**Respuestas**", "", "| Estado | Significado |", "| --- | --- |"]
    for codigo, r in op["responses"].items():
        lineas.append(f"| {codigo} | {CORRECTA if codigo == '200' else r['description']} |")
    lineas.append("")
    esquema = respuesta_200(spec, op)
    if esquema:
        lineas += tabla_de_campos("Campos de la respuesta (200)", esquema, con_regla=False)
    lineas += datos_extra(ruta)
    lineas += ["**Ejemplos**", ""]
    for ej in EJEMPLOS:
        if ej["metodo"] == metodo.upper() and ruta_de(ej["ruta"], spec["paths"]) == ruta:
            lineas += seccion_ejemplo(cliente, ej)
    return lineas


def seccion_errores(spec):
    lineas = [
        "## Formato de los errores",
        "",
        "Todos los errores tienen la misma forma, y no repiten lo que envió quien consulta:",
        "",
        "| Campo | Descripción |",
        "| --- | --- |",
    ]
    for nombre, e in esquema_de(spec, "#/ErrorRespuesta")["properties"].items():
        lineas.append(f"| `{nombre}` | {e.get('description', '')} |")
    lineas += ["", "Cada elemento de `campos`:", "", "| Campo | Descripción |", "| --- | --- |"]
    for nombre, e in esquema_de(spec, "#/CampoInvalido")["properties"].items():
        lineas.append(f"| `{nombre}` | {e.get('description', '')} |")
    return lineas + [
        "",
        "El texto de `problema` es el de la librería de validación (pydantic), en inglés.",
        "",
    ]


def sin_ejemplos(spec):
    """Operaciones del servicio que ningún ejemplo ilustra."""
    cubiertas = {(ej["metodo"], ruta_de(ej["ruta"], spec["paths"])) for ej in EJEMPLOS}
    return [
        f"{metodo.upper()} {ruta}"
        for ruta, metodos in spec["paths"].items()
        for metodo in metodos
        if (metodo.upper(), ruta) not in cubiertas
    ]


def documento():
    with con_entorno(), sin_registros():
        cliente = TestClient(app, raise_server_exceptions=False)
        spec = app.openapi()
        lineas = [
            "# Referencia de la API",
            "",
            "Generado por `python -m verificacion.generar_api_md`: cada respuesta es la que",
            "el servicio devuelve. No se edita a mano: los cambios van en",
            "`verificacion/ejemplos_api.py` o en el contrato del servicio, y después se",
            "regenera. `python -m verificacion.generar_api_md --comprobar` avisa si está viejo.",
            "",
            f"Dirección base: {BASE}. La documentación interactiva está en {BASE}/docs.",
            "Si arrancaste el servicio en otro puerto porque el 8000 estaba ocupado,",
            "cambia 8000 por ese número en cada comando.",
            "",
            "Cada ejemplo trae el comando `curl` y la misma petición en una línea de",
            "Python, que sirve en Windows PowerShell. Esa línea usa `httpx2`, que se",
            "instala con `requirements-dev.txt`.",
            "",
            "Las respuestas son las del modelo simulado y sin archivo `.env`, salvo los",
            "ejemplos que dicen con qué variables se obtienen. El `traza_id` cambia en",
            f"cada consulta; aquí se muestra como `{TRAZA_ABREVIADA}`.",
            "",
        ]
        for ruta, metodos in spec["paths"].items():
            for metodo, op in metodos.items():
                lineas += seccion_operacion(cliente, spec, metodo, ruta, op)
        lineas += seccion_errores(spec)
    return "\n".join(lineas)


def main(argumentos):
    faltan = sin_ejemplos(app.openapi())
    if faltan:
        print("sin ejemplos: " + ", ".join(faltan))
        return 1
    texto = documento()
    if "--comprobar" in argumentos:
        actual = SALIDA.read_text(encoding="utf-8") if SALIDA.exists() else ""
        if actual != texto:
            print(f"{SALIDA} está desactualizado: ejecuta python -m verificacion.generar_api_md")
            return 1
        print(f"{SALIDA} está al día con el servicio")
        return 0
    SALIDA.write_text(texto, encoding="utf-8")
    print(f"escrito {SALIDA}: {len(EJEMPLOS)} ejemplos ejecutados")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
