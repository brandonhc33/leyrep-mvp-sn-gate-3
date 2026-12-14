"""Sigue el README al pie de la letra sobre un clon limpio: cinco pasos.

Uso:
    python -m verificacion.probar_en_frio [--puerto N]

Se ejecuta desde la raíz del repositorio, con todo guardado en git: solo lo que
está en un commit llega al clon. Los comandos se toman del README del clon, no de
una lista aparte: la instalación de «Instalación para desarrollo» y el arranque sin
Docker de «Cómo arrancar». Instalar las dependencias en un entorno nuevo usa la
red y tarda unos minutos.

El clon corre como en un equipo nuevo: sin `.env` y sin las variables que
declara `.env.example` (las del entorno se quitan), así que atiende el modelo
simulado y no se usa ninguna clave.

Con --puerto, el servicio arranca en ese puerto y no en el que dice el README, y
la salida lo declara. Sirve cuando otro programa ocupa el puerto del README.

Adaptado de la actividad del bloque 44.
"""

import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import textwrap
import time
import urllib.request
from pathlib import Path

from verificacion.verificar_readme import README, cuerpo_de

WINDOWS = os.name == "nt"
PREGUNTA = "¿Qué es un productor de un producto prioritario?"
# La fuente que el README promete para esa pregunta en «Cómo comprobar que funciona».
FUENTE_ESPERADA = ("Ley 20.920", "3")
ESPERA_S = 60


def lineas_de_codigo(texto, clave, contiene=None):
    """Líneas del primer bloque de código de la sección `clave` (que contenga `contiene`)."""
    cuerpo = cuerpo_de(texto, clave)
    for bloque in cuerpo.split("```")[1::2]:
        lineas = [linea.strip() for linea in bloque.splitlines()[1:]]
        lineas = [linea for linea in lineas if linea and not linea.startswith("#")]
        if contiene is None or any(contiene in linea for linea in lineas):
            return lineas
    return []


def ejecutar(orden, carpeta, entorno):
    r = subprocess.run(
        orden, shell=True, cwd=carpeta, env=entorno,
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    salida = [linea for linea in (r.stdout + r.stderr).splitlines() if linea.strip()]
    return r.returncode, (salida[-1][:110] if salida else "")


def git(*args, cwd=None):
    r = subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8",
        errors="replace",
    )
    return r.returncode, r.stdout.strip()


def carpeta_scripts(venv):
    """Dónde deja el entorno virtual pip y uvicorn."""
    return venv / ("Scripts" if WINDOWS else "bin")


def entorno_limpio(clon):
    """El entorno de un equipo nuevo: el .venv del clon primero y sin las variables del proyecto."""
    ejemplo = (clon / ".env.example").read_text(encoding="utf-8")
    entorno = dict(os.environ)
    for nombre in re.findall(r"^([A-Z][A-Z0-9_]*)=", ejemplo, re.M):
        entorno.pop(nombre, None)
    for nombre in ("PYTHONPATH", "VIRTUAL_ENV"):
        entorno.pop(nombre, None)
    entorno["PATH"] = f"{carpeta_scripts(clon / '.venv')}{os.pathsep}{entorno['PATH']}"
    entorno["PYTHONUTF8"] = "1"
    return entorno


def detener(proceso):
    """Cierra el servicio y todo lo que arrancó."""
    if WINDOWS:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proceso.pid)], capture_output=True)
    else:
        proceso.terminate()
    proceso.wait()


def puerto_libre(puerto):
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", puerto)) != 0


def pedir(puerto, ruta, cuerpo=None):
    datos = json.dumps(cuerpo).encode("utf-8") if cuerpo else None
    peticion = urllib.request.Request(
        f"http://127.0.0.1:{puerto}{ruta}", data=datos,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(peticion, timeout=10) as r:
        return json.load(r)


def esperar_salud(puerto, proceso):
    """La respuesta de /salud, o None si el servicio no respondió o se cerró."""
    limite = time.monotonic() + ESPERA_S
    while time.monotonic() < limite and proceso.poll() is None:
        try:
            return pedir(puerto, "/salud")
        except OSError:
            time.sleep(0.5)
    return None


def paso(resultados, id_, nombre, ok, evidencia):
    resultados.append((id_, nombre, ok, evidencia))
    linea = f"{'PASA ' if ok else 'FALLA'} {id_} {nombre} -> {evidencia}"
    print(textwrap.fill(linea, 78, subsequent_indent="      "), flush=True)
    return ok


def clonar(resultados, clon):
    """FRIO-1: el clon recibe lo que está en git, y se avisa de lo que no está."""
    codigo, _ = git("clone", "--quiet", ".", str(clon))
    _, archivos = git("ls-files", cwd=clon)
    _, commit = git("rev-parse", "--short", "HEAD", cwd=clon)
    _, cambios = git("status", "--porcelain")
    if cambios:
        print(f"AVISO: {len(cambios.splitlines())} archivo(s) sin guardar en git; el clon no los recibe.")
    n = len(archivos.splitlines())
    return paso(resultados, "FRIO-1", "clon limpio", codigo == 0 and n > 0,
                f"{n} archivos llegan desde git (commit {commit})")


def instalar(resultados, clon, texto, entorno):
    """FRIO-2: los comandos de la instalación del README; se detiene en el primero que falla."""
    # La activación no se ejecuta: el PATH del entorno ya pone el .venv del clon primero.
    pasos = [
        linea for linea in lineas_de_codigo(texto, "instalacion")
        if not linea.startswith(("source", ".venv\\"))
    ]
    if not pasos:
        return paso(resultados, "FRIO-2", "instalacion", False,
                    "el README no trae comandos de instalacion")
    inicio = time.monotonic()
    for orden in pasos:
        codigo, ultima = ejecutar(orden, clon, entorno)
        if codigo != 0:
            return paso(resultados, "FRIO-2", "instalacion", False,
                        f"{orden!r} termina con {codigo}: {ultima}")
    return paso(resultados, "FRIO-2", "instalacion", True,
                f"{len(pasos)} comandos del README terminaron bien en "
                f"{time.monotonic() - inicio:.0f} s")


def arrancar_y_preguntar(resultados, clon, texto, entorno, puerto_pedido):
    """FRIO-4 y FRIO-5: arranca con el comando del README y hace la consulta que promete."""
    arranque = lineas_de_codigo(texto, "arrancar", "uvicorn")
    if not arranque:
        return paso(resultados, "FRIO-4", "arranque", False,
                    "el README no dice como arrancar sin Docker")
    orden = arranque[0]
    m = re.search(r"--port +(\d+)", orden)
    puerto = int(m.group(1)) if m else 8000
    nota = ""
    if puerto_pedido and puerto_pedido != puerto:
        nota = f" (en el {puerto_pedido} y no en el {puerto} del README, por --puerto)"
        orden = re.sub(r"--port +\d+", f"--port {puerto_pedido}", orden) if m else \
            f"{orden} --port {puerto_pedido}"
        puerto = puerto_pedido
    if not puerto_libre(puerto):
        return paso(resultados, "FRIO-4", "arranque", False,
                    f"el puerto {puerto} está ocupado por otro programa; elige otro "
                    "con --puerto (no detengas un programa que no sabes qué hace)")
    servidor = subprocess.Popen(
        orden if WINDOWS else "exec " + orden, shell=True, cwd=clon, env=entorno,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        inicio = time.monotonic()
        salud = esperar_salud(puerto, servidor)
        if salud is None:
            return paso(resultados, "FRIO-4", "arranque", False,
                        f"el servicio no respondio en {ESPERA_S} s{nota}")
        paso(resultados, "FRIO-4", "arranque", salud.get("estado") == "ok",
             f"/salud responde en {time.monotonic() - inicio:.0f} s{nota}: {salud}")
        r = pedir(puerto, "/consultas", {"pregunta": PREGUNTA})
        fuentes = [(f["norma"], f["articulo"]) for f in r.get("fuentes", [])]
        citadas = ", ".join(f"{n} art. {a}" for n, a in fuentes) or "ninguna"
        return paso(resultados, "FRIO-5", "consulta", FUENTE_ESPERADA in fuentes,
                    f"fuentes: {citadas}")
    finally:
        detener(servidor)


def recorrido(resultados, puerto_pedido):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        clon = Path(tmp) / "proyecto"
        if not clonar(resultados, clon):
            return
        texto = (clon / README).read_text(encoding="utf-8")
        entorno = entorno_limpio(clon)
        if not instalar(resultados, clon, texto, entorno):
            return
        codigo, ultima = ejecutar("python -m pytest -q", clon, entorno)
        paso(resultados, "FRIO-3", "pruebas", codigo == 0, ultima)
        arrancar_y_preguntar(resultados, clon, texto, entorno, puerto_pedido)


def main(argumentos):
    puerto = int(argumentos[argumentos.index("--puerto") + 1]) if "--puerto" in argumentos else None
    resultados = []
    recorrido(resultados, puerto)
    cumplidos = sum(ok for _, _, ok, _ in resultados)
    print(f"\n{cumplidos} de {len(resultados)} pasos cumplidos")
    return 0 if resultados and all(ok for _, _, ok, _ in resultados) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
