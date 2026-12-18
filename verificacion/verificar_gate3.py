"""Calcula el puntaje del Gate 3 con la evidencia del proyecto.

Uso:
    python -m verificacion.verificar_gate3                # sin Docker: provisional
    python -m verificacion.verificar_gate3 --con-docker   # también lo que vive en
                                                          # los contenedores
    python -m verificacion.verificar_gate3 --escribir     # guarda docs/gate3.md

Se ejecuta desde la raíz del repositorio, con el entorno de desarrollo. No repite
ninguna comprobación: ejecuta los verificadores que ya existen, lee cuántas
comprobaciones cumplió cada uno y los agrupa por criterio de la rúbrica
(`verificacion/rubrica_gate3.py`).

Con --con-docker, el propio verificador maneja los contenedores de este proyecto
(y ningún otro): parte con la solución apagada, la fuente "stack" la levanta y la
apaga, y se vuelve a levantar para "ejecucion" y "registro". Al terminar la deja
apagada. Los puertos de los contenedores salen del `.env` (PUERTO_API y
PUERTO_INTERFAZ); la prueba en frío usa el 8011 y la demo el 8012 y el 8013, para no
chocar con los programas que ocupan el 8000 y el 8001 en el equipo del autor.

Adaptado de la actividad del bloque S2: los verificadores se ejecutan con
`python -m`, la prueba en frío y la demo reciben su puerto y el informe anota el
commit que se evaluó.
"""

import datetime
import hashlib
import json
import os
import math
import re
import subprocess
import sys
import textwrap
from pathlib import Path

from verificacion.rubrica_gate3 import CRITERIOS, ENTREGABLES, NO_COMPENSABLES, UMBRAL

INFORME = Path("docs/gate3.md")
TOPE_DE_UNA_FUENTE = 300
# La prueba en frío clona e instala las dependencias: tarda minutos.
TOPES = {"frio": 900}
PUERTO_FRIO = "8011"
PUERTO_DEMO = "8012"
PY = sys.executable


def m(modulo, *args):
    return [PY, "-m", f"verificacion.{modulo}", *args]


IA = [
    "tests/parciales/" + n for n in (
        "test_cadena.py", "test_fundamentacion.py", "test_modelo.py",
        "test_respaldo.py", "test_recuperar.py", "test_prompt.py",
    )
]
# fuente -> (orden, requiere Docker)
FUENTES = {
    "ficha": (m("verificar_ficha_completa"), False),
    "decisiones": (m("verificar_decisiones"), False),
    "frio": (m("probar_en_frio", "--puerto", PUERTO_FRIO), False),
    "demo": (m("ensayo_demo", "--puerto", PUERTO_DEMO), False),
    "respaldo": (m("ensayo_demo", "--puerto", PUERTO_DEMO, "--comprobar"), False),
    "mitigaciones": (m("verificar_mitigaciones"), False),
    "ia": ([PY, "-m", "pytest", "-q", *IA], False),
    "servicio": (m("verificar_servicio"), False),
    "api_md": (m("generar_api_md", "--comprobar"), False),
    "dockerfile": (m("verificar_dockerfile"), False),
    "compose": (m("verificar_entrega"), False),
    "pytest": ([PY, "-m", "pytest", "-q"], False),
    "matriz": (m("verificar_matriz"), False),
    "parciales": (m("verificar_parciales"), False),
    "riesgos": (m("verificar_riesgos"), False),
    "secretos": (m("buscar_secretos"), False),
    "readme": (m("verificar_readme"), False),
    "transferencia": (m("verificar_transferencia"), False),
    "guion": (m("medir_guion"), False),
    "stack": (m("verificar_stack"), True),
    "ejecucion": (m("verificar_ejecucion"), True),
    "registro": (m("verificar_registro"), True),
}
LIMITES_DEL_INFORME = [
    "Que la presentación y el video digan lo correcto: de ellos solo se comprueba que "
    "existen. Lo que se dice se mide en el guion.",
    "Que el tiempo de la demo sea el de una persona real: es una estimación con 130 "
    "palabras por minuto y 8 segundos de teclado por paso.",
    "Que los criterios no compensables sean los definitivos: son una propuesta del "
    "equipo de diseño instruccional que el validador debe confirmar.",
    "Lo que solo confirma el evaluador (ver la sección anterior).",
    "Lo que viva en los contenedores, si el modo fue sin Docker.",
    "Lo que no está en el commit evaluado: la prueba en frío clona el repositorio y solo "
    "ve lo guardado en git.",
]
CUMPLIDAS = re.compile(r"(\d+) de (\d+) (?:comprobaciones|reglas|pasos)")


def cifras_de_pytest(salida):
    cuentas = {}
    for clave in ("passed", "failed", "error"):
        hallados = re.findall(rf"(\d+) {clave}", salida)
        cuentas[clave] = sum(int(n) for n in hallados)
    return cuentas["passed"], sum(cuentas.values())


def leer_cifras(salida, codigo, es_pytest=False):
    """(cumplidas, total) de lo que imprime un verificador."""
    if es_pytest:
        cumplidas, total = cifras_de_pytest(salida)
        if total:
            return cumplidas, total
    vistas = CUMPLIDAS.findall(salida)
    if vistas:
        cumplidas, total = map(int, vistas[-1])
        if codigo != 0 and cumplidas == total:
            total += 1  # algo falló después de la cuenta
        return cumplidas, total
    return (1, 1) if codigo == 0 else (0, 1)


def primera_causa(salida, codigo):
    """La primera línea que explica un fallo, ya sin sangrías."""
    lineas = salida.splitlines()
    for i, linea in enumerate(lineas):
        if linea.startswith(("FALLA", "FAILED")):
            causa = [linea.split(" ", 1)[1].strip()]
            for siguiente in lineas[i + 1:]:
                if not siguiente.startswith("      "):
                    break
                causa.append(siguiente.strip())
            return " ".join(causa)
    utiles = [linea.strip() for linea in lineas if linea.strip()]
    return utiles[-1] if codigo != 0 and utiles else ""


def correr_fuente(nombre):
    """(cumplidas, total, causa del primer fallo o cadena vacía)."""
    orden, _ = FUENTES[nombre]
    tope = TOPES.get(nombre, TOPE_DE_UNA_FUENTE)
    try:
        r = subprocess.run(
            orden, capture_output=True, text=True, encoding="utf-8", errors="replace",
            env={**os.environ, "PYTHONUTF8": "1"}, timeout=tope,
        )
    except subprocess.TimeoutExpired:
        return 0, 1, f"tardó más de {tope} s"
    salida = r.stdout + r.stderr
    cumplidas, total = leer_cifras(salida, r.returncode, "pytest" in orden)
    causa = primera_causa(salida, r.returncode)
    return cumplidas, total, causa if cumplidas != total else ""


def puntuar(resultados):
    """[(criterio, puntos, evidencia)] con la media por fuente."""
    filas = []
    for c in CRITERIOS:
        usadas = [f for f in c["fuentes"] if f in resultados]
        if not usadas:
            filas.append((c, 0.0, "sin evidencia"))
            continue
        fracciones = [resultados[f][0] / resultados[f][1] for f in usadas]
        puntos = c["peso"] * sum(fracciones) / len(fracciones)
        evidencia = ", ".join(f"{f} {resultados[f][0]}/{resultados[f][1]}" for f in usadas)
        filas.append((c, puntos, evidencia))
    return filas


def no_compensables_que_fallan(resultados):
    fallan = []
    for nc in NO_COMPENSABLES:
        if not nc["fuentes"]:
            continue  # solo lo confirma el evaluador
        usadas = [f for f in nc["fuentes"] if f in resultados]
        rotas = [f for f in usadas if resultados[f][0] != resultados[f][1]]
        if not usadas:
            fallan.append((nc, "sin evidencia"))
        elif rotas:
            fallan.append((nc, "falla " + ", ".join(rotas)))
    return fallan


def decidir(puntaje, fallan, omitidas):
    if fallan:
        return "NO APRUEBA", "un criterio no compensable falla"
    if puntaje < UMBRAL:
        return "NO APRUEBA", f"el puntaje no llega a {UMBRAL}"
    if omitidas:
        return "PROVISIONAL", "faltan las comprobaciones con Docker: " + ", ".join(omitidas)
    return "APRUEBA", f"puntaje de al menos {UMBRAL} y nada que falle"


def nota(puntaje):
    """Nota de 1,0 a 7,0 con 60 % de exigencia: UMBRAL puntos dan 4,0.

    Bajo el umbral se trunca a un decimal: 59,3 puntos dan 3,9 y no un 4,0
    redondeado, que se leería como aprobado."""
    if puntaje < UMBRAL:
        return math.floor((1.0 + 3.0 * puntaje / UMBRAL) * 10) / 10
    return 4.0 + 3.0 * (puntaje - UMBRAL) / (100 - UMBRAL)


def confirma_el_evaluador():
    """[(id, qué confirma)] de lo que ningún programa puede comprobar."""
    return [(nc["id"], nc["evaluador"]) for nc in NO_COMPENSABLES if "evaluador" in nc]


def entregables_que_faltan():
    faltan = []
    for nombre, archivos in ENTREGABLES:
        ausentes = [a for a in archivos if not Path(a).is_file()]
        if ausentes:
            faltan.append((nombre, ausentes))
    return faltan


def huella(resultados):
    texto = json.dumps(resultados, sort_keys=True)
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def commit_evaluado():
    """El commit del código y si había código sin guardar al evaluar.

    Los cambios en docs/ no cuentan: el registro de la ejecución y este informe se
    escriben después del commit que describen, como en verificar_registro.
    """
    r = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    if r.returncode != 0:
        return "sin git"
    estado = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True)
    de_codigo = [linea[3:] for linea in estado.stdout.splitlines() if not linea[3:].startswith("docs/")]
    if de_codigo:
        return f"{r.stdout.strip()} (con código sin guardar: {', '.join(de_codigo[:3])})"
    return f"{r.stdout.strip()} (sin cambios de código)"


def informe(modo, resultados, filas, puntaje, fallan, veredicto):
    rotos = {nc["id"]: motivo for nc, motivo in fallan}
    lineas = [
        "# Informe del Gate 3", "",
        "Lo escribe `python -m verificacion.verificar_gate3 --escribir`; con `--con-docker`",
        "entra también lo que vive en los contenedores.", "",
        f"- Fecha: {datetime.date.today().isoformat()}",
        f"- Modo: {modo}",
        f"- Commit evaluado: {commit_evaluado()}",
        f"- Huella de la evidencia: {huella(resultados)}",
        f"- Puntaje: {puntaje:.1f} de 100 (umbral {UMBRAL})",
        f"- Nota: {nota(puntaje):.1f} (escala 1 a 7; {UMBRAL} puntos dan 4.0)",
        f"- Resultado: {veredicto[0]} ({veredicto[1]})", "",
        "## Criterios", "",
        "| ID | Criterio | Peso | Puntos | Evidencia |",
        "| --- | --- | --- | --- | --- |",
    ]
    for c, puntos, evidencia in filas:
        lineas.append(f"| {c['id']} | {c['nombre']} | {c['peso']} | {puntos:.1f} | {evidencia} |")
    lineas += ["", "## No compensables", "", "| ID | Criterio | Estado |", "| --- | --- | --- |"]
    for nc in NO_COMPENSABLES:
        sin_programa = "cumple" if nc["fuentes"] else "lo confirma el evaluador"
        lineas.append(f"| {nc['id']} | {nc['nombre']} | {rotos.get(nc['id'], sin_programa)} |")
    lineas += ["", "## Lo que confirma el evaluador", "", "| ID | Qué confirma |", "| --- | --- |"]
    for id_, que in confirma_el_evaluador():
        lineas.append(f"| {id_} | {que} |")
    lineas += ["", "## Entregables", "", "| Entregable | Archivos |", "| --- | --- |"]
    for nombre, archivos in ENTREGABLES:
        lineas.append(f"| {nombre} | {', '.join(f'`{a}`' for a in archivos)} |")
    lineas += ["", "## Lo que este informe no demuestra", ""]
    lineas += [f"- {limite}" for limite in LIMITES_DEL_INFORME]
    return "\n".join(lineas) + "\n"


def imprimir(marca, nombre, detalle):
    print(textwrap.fill(f"{marca} {nombre} {detalle}", 78, subsequent_indent="      "))


def compose(*args):
    return subprocess.run(
        ["docker", "compose", *args], capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )


def bajar():
    compose("down")


def levantar():
    """Vuelve a levantar la solución; devuelve la causa si no pudo."""
    r = compose("up", "-d", "--build", "--wait", "--wait-timeout", "120")
    if r.returncode == 0:
        return ""
    lineas = [x for x in (r.stdout + r.stderr).splitlines() if x.strip()]
    return lineas[-1][:150] if lineas else "sin mensaje"


def correr_todas(con_docker):
    resultados, omitidas = {}, []
    if con_docker:
        bajar()
    try:
        _correr(con_docker, resultados, omitidas)
    finally:
        if con_docker:
            bajar()
    return resultados, omitidas


def _correr(con_docker, resultados, omitidas):
    for nombre, (_, docker) in FUENTES.items():
        if docker and not con_docker:
            omitidas.append(nombre)
            imprimir("OMITE", nombre, "-> requiere Docker")
            continue
        cumplidas, total, causa = correr_fuente(nombre)
        resultados[nombre] = (cumplidas, total)
        detalle = f"-> {cumplidas} de {total}" + (f": {causa}" if causa else "")
        imprimir("PASA " if cumplidas == total else "FALLA", nombre, detalle)
        if con_docker and nombre == "stack":
            causa = levantar()
            if causa:
                imprimir("FALLA", "levantar", "-> " + causa)


def main(argumentos):
    sys.stdout.reconfigure(errors="replace")
    con_docker = "--con-docker" in argumentos
    faltan = entregables_que_faltan()
    if faltan:
        for nombre, ausentes in faltan:
            imprimir("FALTA", nombre, "-> " + ", ".join(ausentes))
        print(f"\n{len(faltan)} de {len(ENTREGABLES)} entregables incompletos: "
              "no hay nada que evaluar")
        return 1
    resultados, omitidas = correr_todas(con_docker)
    filas = puntuar(resultados)
    puntaje = sum(p for _, p, _ in filas)
    print()
    for c, puntos, _ in filas:
        print(f"{c['id']} {c['nombre']:<40} {puntos:>4.1f} / {c['peso']}")
    print(f"\nPuntaje: {puntaje:.1f} de 100 (umbral {UMBRAL})")
    print(f"Nota: {nota(puntaje):.1f} (escala 1 a 7; {UMBRAL} puntos dan 4.0)")
    fallan = no_compensables_que_fallan(resultados)
    rotos = {nc["id"]: motivo for nc, motivo in fallan}
    for nc in NO_COMPENSABLES:
        if not nc["fuentes"]:
            continue
        motivo = rotos.get(nc["id"])
        imprimir("FALLA" if motivo else "PASA ", nc["id"],
                 nc["nombre"] + (f" -> {motivo}" if motivo else ""))
    for id_, que in confirma_el_evaluador():
        imprimir("EVALUA", id_, "-> " + que)
    veredicto = decidir(puntaje, fallan, omitidas)
    print()
    imprimir("Resultado:", veredicto[0], f"({veredicto[1]})")
    if "--escribir" in argumentos:
        modo = "con Docker" if con_docker else "sin Docker"
        INFORME.write_text(informe(modo, resultados, filas, puntaje, fallan, veredicto),
                           encoding="utf-8")
        print(f"escrito {INFORME}")
    return {"APRUEBA": 0, "PROVISIONAL": 2}.get(veredicto[0], 1)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
