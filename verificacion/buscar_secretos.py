"""Busca valores con forma de secreto en el repositorio y, si se indica, en una imagen.

    python -m verificacion.buscar_secretos [imagen]

Revisa los archivos que git sigue o seguiría (los ignorados, como `.env`, quedan
fuera: ese es el lugar legítimo de los valores). Los hallazgos se imprimen con el
valor casi oculto, para que el propio programa no escriba una clave en la terminal.
No reemplaza una revisión: solo encuentra las formas que conoce.
"""

import re
import subprocess
import sys
from pathlib import Path

CLAVE_GOOGLE = re.compile(r"AIza[0-9A-Za-z_\-]{35}")
# Un nombre en mayúsculas que contiene KEY, TOKEN, SECRET o PASSWORD.
NOMBRE = r"(?<![A-Za-z0-9_])[A-Z][A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*"
NOMBRE_SECRETO = re.compile(NOMBRE)
# Un valor y no una referencia: no empieza con $, { ni <, y tiene al menos cuatro caracteres.
ASIGNACION = re.compile(NOMBRE + r"\s*[=:]\s*[\"']?([^\s\"'${}<>][^\s\"']{3,})")
# En Python el valor debe ir entre comillas, para no confundirlo con otra variable.
ASIGNACION_PY = re.compile(NOMBRE + r"\s*=\s*[\"']([^\"']{4,})[\"']")
# Nombres que parecen de secreto y son públicos: la imagen oficial de Python declara en
# GPG_KEY la huella de la firma de quien publica cada versión.
PUBLICOS = {"GPG_KEY"}
SIN_TEXTO = {".pdf", ".png", ".jpg", ".jpeg", ".gif", ".ico", ".zip", ".sqlite3", ".bin"}


def ocultar(valor):
    return valor[:3] + "***"


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def archivos():
    """Los archivos de texto que git sigue o que seguiría con `git add`."""
    _, listado = git("ls-files", "--cached", "--others", "--exclude-standard")
    rutas = (Path(nombre) for nombre in listado.splitlines())
    return [r for r in rutas if r.is_file() and r.suffix.lower() not in SIN_TEXTO]


def buscar_en_archivos():
    hallazgos = []
    for ruta in archivos():
        texto = ruta.read_text(encoding="utf-8", errors="ignore")
        for n, linea in enumerate(texto.splitlines(), start=1):
            for m in CLAVE_GOOGLE.finditer(linea):
                hallazgos.append(f"{ruta}:{n} {ocultar(m.group())}")
            regla = ASIGNACION_PY if ruta.suffix == ".py" else ASIGNACION
            for m in regla.finditer(linea):
                hallazgos.append(f"{ruta}:{n} valor {ocultar(m.group(1))}")
    return hallazgos


def archivos_limpios():
    hallazgos = buscar_en_archivos()
    if hallazgos:
        return False, f"{len(hallazgos)} hallazgos: {hallazgos[:3]}"
    return True, "ningún valor con forma de secreto"


def env_ignorado():
    codigo, _ = git("check-ignore", "-q", ".env")
    return codigo == 0, ".env figura en .gitignore" if codigo == 0 else "git no ignora .env"


def env_no_versionado():
    _, listado = git("ls-files", ".env")
    return listado == "", "git no sigue el archivo .env" if not listado else "git sigue .env"


def ejemplo_sin_valores():
    ruta = Path(".env.example")
    if not ruta.exists():
        return False, "no existe .env.example"
    con_valor = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        nombre, _, valor = linea.partition("=")
        if not linea.lstrip().startswith("#") and NOMBRE_SECRETO.search(nombre) and valor.strip():
            con_valor.append(nombre)
    if con_valor:
        return False, f"secretos con valor: {con_valor}"
    return True, ".env.example existe y no trae secretos"


def docker_salida(*args):
    r = subprocess.run(["docker", *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def imagen_limpia():
    if len(sys.argv) < 2:
        return True, "sin imagen indicada: no se revisó"
    imagen = sys.argv[1]
    codigo, entorno = docker_salida(
        "image", "inspect", "-f", "{{range .Config.Env}}{{println .}}{{end}}", imagen
    )
    if codigo != 0:
        return False, f"no se pudo leer la imagen {imagen}"
    _, historial = docker_salida("history", "--no-trunc", "--format", "{{.CreatedBy}}", imagen)
    sospechosos = []
    for linea in (entorno + "\n" + historial).splitlines():
        for m in ASIGNACION.finditer(linea):
            if NOMBRE_SECRETO.match(m.group()).group() not in PUBLICOS:
                sospechosos.append(ocultar(m.group(1)))
    if sospechosos:
        return False, f"{imagen} guarda {len(sospechosos)} valores"
    return True, f"{imagen} no guarda valores de secretos"


COMPROBACIONES = [
    ("SEC-1", "archivos sin secretos", archivos_limpios),
    ("SEC-2", ".env ignorado por git", env_ignorado),
    ("SEC-3", ".env fuera del repositorio", env_no_versionado),
    ("SEC-4", ".env.example sin secretos", ejemplo_sin_valores),
    ("SEC-5", "imagen sin secretos", imagen_limpia),
]


def ejecutar():
    cumplidas = 0
    for id_, descripcion, prueba in COMPROBACIONES:
        try:
            ok, evidencia = prueba()
        except Exception as error:
            ok, evidencia = False, f"error: {error!r}"
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    print(f"\n{cumplidas} de {len(COMPROBACIONES)} comprobaciones cumplidas")
    return cumplidas == len(COMPROBACIONES)


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
