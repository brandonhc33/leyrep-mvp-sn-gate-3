"""Genera docs/registro_ejecucion.md con la evidencia de una corrida.

    python -m verificacion.registrar_ejecucion

Necesita la solución en marcha. Escribe solo la zona automática (entre AUTO:INICIO y
AUTO:FIN): lo que haya fuera de esa zona se conserva. No copia cifras de corridas
anteriores: ejecuta los escenarios y las pruebas en el momento.
"""

import datetime
import json
import platform
import re
import subprocess
import sys
from pathlib import Path

import httpx2

from verificacion import ejecutar_escenarios as ee
from verificacion.buscar_secretos import ASIGNACION, CLAVE_GOOGLE
from verificacion.cliente_externo import ServicioAjeno, comprobar_servicio

REGISTRO = Path("docs/registro_ejecucion.md")
BITACORA = Path("docs/bitacora_ajustes.md")
INICIO = "<!-- AUTO:INICIO -->"
FIN = "<!-- AUTO:FIN -->"

# Lo que se declara a mano. El modelo y la recuperación no están aquí: se le preguntan a la API.
COMPONENTES = [
    ("Interfaz web", "real", "contenedor asistente-ley-rep/interfaz"),
    ("API", "real", "contenedor asistente-ley-rep/api"),
    ("Normas", "real", "Ley 20.920, DS 12/2020 y DS 8/2019, convertidas de su PDF oficial"),
    ("Índice", "real", "Chroma, construido dentro de la imagen"),
    ("Registro de estado", "real", "datos/estado_productos.json, escrito a mano de actos oficiales"),
]
LOCALES = ("simulado", "respaldo")
DETALLE_MODELO = {
    "simulado": "ModeloSimulado: copia los fragmentos, sin red ni clave",
    "respaldo": "ModeloRespaldo, porque el modelo real no está disponible",
    "ninguno": "ningún modelo disponible",
}
BUSQUEDA_LOCAL = ("simulado", "por palabras (embedding local), no por significado")
BUSQUEDA_REAL = ("real", "embeddings de Gemini")

PARTE_MANUAL = """## Qué se observó

[COMPLETAR] Lo que viste al ejecutar y que las cifras no dicen.

## Qué no se probó

[COMPLETAR] Lo que esta ejecución no demuestra, en una o dos frases.

## Siguiente paso

[COMPLETAR] Una sola acción concreta para la próxima iteración.
"""


def comando(*args):
    r = subprocess.run(args, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def commit_del_codigo():
    """El commit ejecutado y si había cambios sin confirmar, sin contar el propio registro."""
    codigo, hash_corto = comando("git", "rev-parse", "--short", "HEAD")
    if codigo != 0:
        return "sin commit: el repositorio no tiene commits"
    _, cambios = comando("git", "status", "--porcelain", "--", ".", f":!{REGISTRO}")
    estado = "con cambios sin confirmar" if cambios else "sin cambios"
    return f"{hash_corto} ({estado})"


def imagenes():
    _, texto = comando("docker", "compose", "ps", "--format", "json")
    filas = [json.loads(ln) for ln in texto.splitlines() if ln.startswith("{")]
    return ", ".join(f"{f['Image']} ({f['Health'] or f['State']})" for f in filas)


def pruebas():
    _, texto = comando(sys.executable, "-m", "pytest", "-q")
    cifras = {
        nombre: int(m.group(1)) if (m := re.search(rf"(\d+) {nombre}", texto)) else 0
        for nombre in ("passed", "failed", "skipped")
    }
    return cifras["passed"], cifras["failed"], cifras["skipped"]


def iteraciones():
    if not BITACORA.exists():
        return 0, 0
    filas = [
        ln
        for ln in BITACORA.read_text(encoding="utf-8").splitlines()
        if ln.startswith("| ") and ln[2].isdigit()
    ]
    return len(filas), sum(1 for ln in filas if ln.rstrip().endswith("| conservar |"))


def modelo_activo():
    """Se le pregunta a la API qué modelo atiende: no lo declara este programa."""
    try:
        datos = httpx2.get(ee.base_de("api") + "/salud", timeout=5).json()
    except (httpx2.HTTPError, ValueError):
        return "desconocido"
    return datos.get("modelo_activo", "desconocido") if isinstance(datos, dict) else "desconocido"


def componentes():
    modelo = modelo_activo()
    if modelo in LOCALES:
        busqueda = BUSQUEDA_LOCAL
        fila_modelo = ("Modelo", modelo, DETALLE_MODELO[modelo])
    elif modelo in ("ninguno", "desconocido"):
        busqueda = ("desconocido", "no se pudo consultar")
        fila_modelo = ("Modelo", modelo, DETALLE_MODELO.get(modelo, "no se pudo consultar"))
    else:
        busqueda = BUSQUEDA_REAL
        fila_modelo = ("Modelo", "real", f"Gemini ({modelo})")
    return [*COMPONENTES, ("Búsqueda", *busqueda), fila_modelo]


def zona_automatica():
    resultados = ee.correr("interfaz")
    cumplidos = sum(1 for r in resultados if not r["motivos"])
    pasan, fallan, omitidas = pruebas()
    hechas, conservadas = iteraciones()
    ahora = datetime.datetime.now(datetime.UTC)
    lineas = [
        "## Ejecución",
        "",
        "| Campo | Valor |",
        "|---|---|",
        f"| Fecha (UTC) | {ahora:%Y-%m-%d %H:%M:%S} |",
        f"| Commit del código | {commit_del_codigo()} |",
        f"| Python | {platform.python_version()} |",
        f"| Imágenes | {imagenes()} |",
        "",
        "## Componentes",
        "",
        "| Componente | Modo | Detalle |",
        "|---|---|---|",
    ]
    lineas += [f"| {c} | {m} | {d} |" for c, m, d in componentes()]
    lineas += [
        "",
        "## Resultados",
        "",
        f"- Escenarios: {cumplidos} de {len(resultados)} cumplidos (por la interfaz).",
        f"- Pruebas automáticas: {pasan} pasan, {fallan} fallan, {omitidas} se omiten.",
        f"- Ajustes: {hechas} iteraciones, {conservadas} conservadas "
        "(ver docs/bitacora_ajustes.md).",
        "",
        "| Escenario | Categoría | Resultado |",
        "|---|---|---|",
    ]
    for r in resultados:
        veredicto = "pasa" if not r["motivos"] else "; ".join(r["motivos"]).replace("|", "/")
        lineas.append(f"| {r['id']} | {r['categoria']} | {veredicto} |")
    return "\n".join(lineas)


def con_forma_de_secreto(texto):
    return bool(CLAVE_GOOGLE.search(texto) or ASIGNACION.search(texto))


def armar(zona, previo):
    if previo and INICIO in previo and FIN in previo:
        antes, _, resto = previo.partition(INICIO)
        _, _, despues = resto.partition(FIN)
        return f"{antes}{INICIO}\n{zona}\n{FIN}{despues}"
    return f"# Registro de ejecución\n\n{INICIO}\n{zona}\n{FIN}\n\n{PARTE_MANUAL}"


def main():
    try:
        httpx2.get(ee.base_de("interfaz") + "/salud", timeout=5).raise_for_status()
        with httpx2.Client(base_url=ee.base_de("api"), timeout=5) as cliente:
            comprobar_servicio(cliente)
    except (httpx2.HTTPError, ServicioAjeno) as error:
        print(f"La solución no responde ({error}): ejecuta docker compose up -d --wait")
        return 1
    zona = zona_automatica()
    previo = REGISTRO.read_text(encoding="utf-8") if REGISTRO.exists() else ""
    texto = armar(zona, previo)
    if con_forma_de_secreto(texto):
        print("El registro tiene forma de secreto: no se escribió.")
        return 1
    REGISTRO.write_text(texto, encoding="utf-8")
    print(f"Registro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
