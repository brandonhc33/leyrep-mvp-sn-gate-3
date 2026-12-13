"""Verifica que el README sea completo y que no mienta: ocho reglas.

Uso:
    python -m verificacion.verificar_readme

Se ejecuta desde la raíz del repositorio. No usa Docker ni claves: los comandos
de Docker del README los cubren verificar_stack y verificar_entrega. Lee la
carpeta de trabajo, no lo que está en git: lo que solo existe en tu equipo lo
encuentra la prueba en frío (python -m verificacion.probar_en_frio).

Adaptado de la actividad del bloque 44 a este proyecto: los comandos son
`python -m verificacion.…`, las variables se leen con `_variable("…")` además de
`os.environ.get("…")`, y los puertos de compose.yaml se publican con una variable
y su valor por omisión.
"""

import re
import subprocess
import sys
import textwrap
from pathlib import Path

from verificacion import buscar_secretos
from verificacion.contar_friccion import normal, secciones
from verificacion.verificar_entrega import citas_del_readme, ignorado_por_git

README = Path("README.md")
SECCIONES = {
    "requisitos": "Requisitos",
    "instalacion": "Instalación",
    "configuracion": "Configuración",
    "arrancar": "Cómo arrancar",
    "comprobar": "Cómo comprobar",
    "pruebas": "Pruebas",
    "decisiones": "Decisiones",
    "limitaciones": "Limitaciones",
    "estructura": "Estructura",
    "problemas": "Problemas frecuentes",
}
# Módulos de terceros que el README puede ejecutar con python -m.
MODULOS = {"pytest", "venv", "uvicorn", "pip"}
# Una variable leída en el código: os.environ.get("X") o el _variable("X") de config.py.
LECTURA = re.compile(r'(?:environ\.get|_variable)\(\s*"([A-Z][A-Z0-9_]*)"')
ETIQUETA = re.compile(r"\((secreto|configuracion)\)|\|\s*(secreto|configuracion)\s*\|")
# Un puerto publicado: "127.0.0.1:${PUERTO_API:-8000}:8000" o "8000:8000".
PUBLICADO = re.compile(r'"(?:[\d.]+:)?(?:\$\{\w+:-)?(\d+)\}?:\d+"')
# Variables delante de un comando, como en PUERTO_API=8010 python -m …
ASIGNACIONES = re.compile(r"^(?:[A-Z_][A-Z0-9_]*=\S*\s+)+")


def cuerpo_de(texto, clave):
    """El texto de la primera sección cuyo título contiene `clave`."""
    for titulo, cuerpo in secciones(texto).items():
        if clave in titulo:
            return cuerpo
    return ""


def candidatos(texto):
    """Comandos del README: líneas de los bloques de código y código en línea."""
    comandos = []
    for bloque in re.findall(r"```[^\n]*\n(.*?)```", texto, re.S):
        comandos += [linea.strip() for linea in bloque.splitlines()]
    sin_bloques = re.sub(r"```.*?```", "", texto, flags=re.S)
    comandos += re.findall(r"`([^`\n]+)`", sin_bloques)
    return [ASIGNACIONES.sub("", c) for c in comandos if c and not c.startswith("#")]


def modulo_existe(nombre):
    """Un módulo propio existe si está su archivo o su paquete."""
    base = Path(*nombre.split("."))
    return base.with_suffix(".py").is_file() or (base / "__init__.py").is_file()


def secciones_presentes(texto):
    """Regla 1: las diez secciones, reconocidas por una palabra del título."""
    titulos = list(secciones(texto))
    faltan = [nombre for clave, nombre in SECCIONES.items() if not any(clave in t for t in titulos)]
    if faltan:
        return False, "faltan las secciones: " + ", ".join(faltan)
    return True, f"{len(SECCIONES)} secciones presentes"


def variables(texto, raiz=Path(".")):
    """Regla 2: .env.example, el código y la sección de configuración dicen lo mismo."""
    ejemplo = (raiz / ".env.example").read_text(encoding="utf-8")
    declaradas = set(re.findall(r"^([A-Z][A-Z0-9_]*)=", ejemplo, re.M))
    leidas = set()
    for ruta in (raiz / "servicio").rglob("*.py"):
        leidas |= set(LECTURA.findall(ruta.read_text(encoding="utf-8")))
    cuerpo = cuerpo_de(texto, "configuracion")
    lineas = {}
    for nombre in re.findall(r"`([A-Z][A-Z0-9_]{2,})`", cuerpo):
        lineas.setdefault(nombre, next(lin for lin in cuerpo.splitlines() if f"`{nombre}`" in lin))
    problemas = [f"{n} se lee en el codigo y no esta en .env.example" for n in sorted(leidas - declaradas)]
    problemas += [f"{n} no esta documentada en el README" for n in sorted(declaradas - set(lineas))]
    problemas += [f"{n} esta en el README y no existe" for n in sorted(set(lineas) - declaradas)]
    problemas += [
        f"{n} no dice si es secreto o configuracion"
        for n, linea in sorted(lineas.items())
        if not ETIQUETA.search(normal(linea))
    ]
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(declaradas)} variables, todas documentadas"


def comandos_validos(texto):
    """Regla 3: cada comando apunta a un archivo, módulo o dependencia que existe."""
    problemas, vistos = [], 0
    for c in candidatos(texto):
        for modulo in re.findall(r"(?:^|\s)python3? +-m +([\w.]+)", c):
            vistos += 1
            if modulo.split(".")[0] not in MODULOS and not modulo_existe(modulo):
                problemas.append(f"no existe el modulo {modulo}")
        for archivo in re.findall(r"(?:^|\s)python3? +([\w./-]+\.py)\b", c):
            vistos += 1
            if not Path(archivo).is_file():
                problemas.append(f"no existe {archivo}")
        for modulo in re.findall(r"(?:^|\s)uvicorn +([\w.]+):\w+", c):
            vistos += 1
            if not modulo_existe(modulo):
                problemas.append(f"no existe el modulo {modulo}")
        m = re.match(r"cp +(\S+) +\S+$", c) or re.match(r"pip install -r +(\S+)", c)
        if m:
            vistos += 1
            if not Path(m.group(1)).is_file():
                problemas.append(f"no existe {m.group(1)}")
    if vistos == 0:
        return False, "el README no trae ningun comando que ejecutar"
    if problemas:
        return False, "; ".join(sorted(set(problemas)))
    return True, f"{vistos} comandos apuntan a archivos que existen"


def rutas_validas(texto):
    """Regla 4: los archivos que el README cita, en código o en enlaces, existen.

    Usa la misma lectura que verificar_entrega. Lo que git ignora, como `.env` o
    el índice, se crea en tu equipo y no se exige.
    """
    citas = citas_del_readme(texto)
    if not citas:
        return False, "el README no cita ningun archivo del proyecto"
    faltan = [c for c in citas if not Path(c).exists() and not ignorado_por_git(c)]
    if faltan:
        return False, "; ".join(f"no existe {c}" for c in faltan)
    return True, f"{len(citas)} rutas citadas, todas existen"


def puertos(texto, raiz=Path(".")):
    """Regla 5: los puertos del README son los que publica compose.yaml."""
    reales = set(PUBLICADO.findall((raiz / "compose.yaml").read_text(encoding="utf-8")))
    citados = set(re.findall(r"127\.0\.0\.1:(\d+)", texto))
    problemas = [f"el puerto {p} de compose.yaml no esta" for p in sorted(reales - citados)]
    problemas += [f"el README usa {p} y compose.yaml no" for p in sorted(citados - reales)]
    if not reales:
        problemas.append("compose.yaml no publica ningun puerto")
    if problemas:
        return False, "; ".join(problemas)
    return True, "puertos del README: " + ", ".join(sorted(reales))


def sin_secretos(texto):
    """Regla 6: ninguna clave ni valor de secreto, con las formas de buscar_secretos."""
    hallazgos = []
    for n, linea in enumerate(texto.splitlines(), start=1):
        if buscar_secretos.CLAVE_GOOGLE.search(linea):
            hallazgos.append(f"linea {n}: clave")
        if buscar_secretos.ASIGNACION.search(linea):
            hallazgos.append(f"linea {n}: valor de secreto")
    if hallazgos:
        return False, "; ".join(hallazgos)
    return True, "ninguna clave ni valor de secreto"


def version_de_python(texto, raiz=Path(".")):
    """Regla 7: la versión de Python del README es la de la imagen."""
    docker = (raiz / "Dockerfile").read_text(encoding="utf-8")
    imagen = re.search(r"FROM python:(\d+\.\d+)", docker).group(1)
    citadas = re.findall(r"Python (\d+\.\d+)", texto)
    if imagen not in citadas:
        dice = ", ".join(sorted(set(citadas))) or "ninguna"
        return False, f"la imagen usa {imagen}; el README dice {dice}"
    otras = sorted(set(citadas) - {imagen})
    if otras:
        return False, f"la imagen usa {imagen}; el README dice tambien {', '.join(otras)}"
    return True, f"el README y la imagen coinciden: Python {imagen}"


def pruebas_ejecutan(texto):
    """Regla 8: el comando de pruebas que el README documenta termina bien."""
    if "python -m pytest -q" not in texto:
        return False, "el README no dice como ejecutar las pruebas"
    r = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-x"], capture_output=True, text=True
    )
    ultima = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
    if r.returncode != 0:
        return False, f"pytest termina con {r.returncode}: {ultima}"
    return True, "el comando de pruebas del README termina bien"


REGLAS = [
    ("README-1", "secciones", secciones_presentes),
    ("README-2", "variables", variables),
    ("README-3", "comandos", comandos_validos),
    ("README-4", "rutas", rutas_validas),
    ("README-5", "puertos", puertos),
    ("README-6", "secretos", sin_secretos),
    ("README-7", "version de Python", version_de_python),
    ("README-8", "pruebas", pruebas_ejecutan),
]


def main(argumentos):
    ruta = Path(argumentos[0]) if argumentos else README
    texto = ruta.read_text(encoding="utf-8")
    cumplidas = 0
    for id_, nombre, regla in REGLAS:
        ok, evidencia = regla(texto)
        cumplidas += ok
        linea = f"{'PASA ' if ok else 'FALLA'} {id_} {nombre} -> {evidencia}"
        print(textwrap.fill(linea, 78, subsequent_indent="      "))
    print(f"\n{cumplidas} de {len(REGLAS)} comprobaciones cumplidas")
    return 0 if cumplidas == len(REGLAS) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
