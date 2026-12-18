"""Mide el guion de la defensa técnica contra el proyecto.

Uso:
    python -m verificacion.medir_guion

Se ejecuta desde la raíz del repositorio. Comprueba nueve reglas sobre
docs/defensa.md: las cinco partes y sus minutos, que cada parte quepa en su tiempo
a 130 palabras por minuto, que cada identificador citado exista, que la parte de
riesgos nombre los de mayor riesgo residual, que las cifras coincidan con las del
proyecto, que cada tecnología nombrada esté en el código o la configuración, la
tabla de diapositivas, que la demo liste los mismos pasos que ensayo_demo, y que no
queden pendientes ni secretos. Termina con código 0 solo si se cumplen todas.

Adaptado de la actividad del bloque S2 (unidad 3.7). Además de R, D, LIM, T y A,
reconoce los identificadores de las alucinaciones (H), la matriz de pruebas (MP),
la prueba con el modelo real (G) y la medición de las 24 preguntas (P).
"""

import re
import subprocess
import sys
import textwrap
from pathlib import Path

from verificacion import ataques, riesgos, transferencia
from verificacion.alucinaciones import SONDAS
from verificacion.contar_friccion import normal
from verificacion.ejecutar_matriz import cargar
from verificacion.ejemplos_api import EJEMPLOS
from verificacion.preguntas_propias import PREGUNTAS
from verificacion.probar_modelo_real import LIMITACIONES as LIMITACIONES_MODELO_REAL
from verificacion.verificar_readme import sin_secretos

GUION = Path("docs/defensa.md")
DECISIONES = Path("docs/decisiones.md")
LIMITACIONES = Path("docs/limitaciones.md")
PALABRAS_POR_MINUTO = 130
# El curso fija 8 minutos y 8 diapositivas. Esta defensa usa 9 de cada uno: la parte
# de riesgos tiene un minuto y una diapositiva más, para mostrar la matriz completa.
MINUTOS_TOTALES = 9
CLAVES = ("problema", "arquitectura", "riesgos", "demo", "cierre")
MAX_DIAPOSITIVAS = 9
TECNOLOGIAS = (
    "FastAPI", "Docker", "Gemini", "Chroma", "LangChain", "LangGraph", "Redis",
    "PostgreSQL", "Kubernetes", "uvicorn", "pydantic",
)
# Lo que no es código ni configuración del proyecto: entornos, copias locales de los
# bloques, el índice construido, las normas y las pruebas.
IGNORAR = {".git", ".venv", "__pycache__", ".pytest_cache", "tests", ".bloques",
           "indice_normas", "datos"}
SUFIJOS = {".py", ".txt", ".yaml", ".yml", ".toml", ""}
IDENTIFICADOR = re.compile(r"\b(R|D|LIM|T|A|H|MP|G|P)-(\d{2})\b")
CIFRA = re.compile(r"\b(\d+)\s+(pruebas|riesgos|decisiones|limitaciones|ejemplos|ataques)\b")
PENDIENTE = re.compile(r"\[COMPLETAR\]|\bTODO\b", re.I)


def palabras(texto):
    return len(re.findall(r"\S+", texto))


def hablado(cuerpo):
    """Lo que dices en voz alta: sin tablas, listas, código ni títulos."""
    lineas = [
        linea for linea in cuerpo.splitlines()
        if linea.strip() and not linea.startswith(("|", "- ", "```", "#", ">"))
    ]
    return " ".join(lineas)


def secciones_del_guion(texto):
    """Lista de (clave, minutos, cuerpo) en el orden del archivo."""
    patron = re.compile(r"^## \d+\. ([^\n(]+?) \((\d+) min\)\n(.*?)(?=^## |\Z)", re.M | re.S)
    return [
        (normal(titulo).split()[0], int(minutos), cuerpo)
        for titulo, minutos, cuerpo in patron.findall(texto)
    ]


def cuerpo_de(texto, clave):
    for c, _, cuerpo in secciones_del_guion(texto):
        if c == clave:
            return cuerpo
    return ""


def ids_existentes():
    """Lo que el proyecto declara, preguntado a sus módulos y documentos."""
    decisiones = re.findall(r"^## (D-\d{2})", DECISIONES.read_text(encoding="utf-8"), re.M)
    limitaciones = re.findall(r"^\| (LIM-\d{2}) ", LIMITACIONES.read_text(encoding="utf-8"), re.M)
    return {
        "R": {r["id"] for r in riesgos.RIESGOS},
        "D": set(decisiones),
        "LIM": set(limitaciones),
        "T": {o["id"] for o in transferencia.OBSERVACIONES},
        "A": {a["id"] for a in ataques.ATAQUES},
        "H": {s["id"] for s in SONDAS},
        "MP": {e["id"] for e in cargar("matriz_pruebas")},
        "G": {g["id"] for g in LIMITACIONES_MODELO_REAL},
        "P": {p["id"] for p in PREGUNTAS},
    }


def citados(cuerpo):
    return {f"{p}-{n}" for p, n in IDENTIFICADOR.findall(cuerpo)}


def secciones_y_tiempo(texto):
    hechas = secciones_del_guion(texto)
    claves = [c for c, _, _ in hechas]
    faltan = [c for c in CLAVES if c not in claves]
    if faltan:
        return False, "faltan las secciones: " + ", ".join(faltan)
    if claves != list(CLAVES):
        return False, "el orden debe ser: " + ", ".join(CLAVES)
    total = sum(m for _, m, _ in hechas)
    if total != MINUTOS_TOTALES:
        return False, f"las secciones suman {total} min y la defensa dura {MINUTOS_TOTALES}"
    return True, f"5 secciones, {total} minutos en total"


def palabras_por_seccion(texto):
    problemas, partes = [], []
    for clave, minutos, cuerpo in secciones_del_guion(texto):
        if clave == "demo":
            continue
        n = palabras(hablado(cuerpo))
        tope = minutos * PALABRAS_POR_MINUTO
        partes.append(f"{clave} {n}/{tope}")
        if n > tope:
            problemas.append(f"{clave}: {n} palabras y caben {tope} en {minutos} min")
    if not partes:
        return False, "no hay secciones habladas que medir"
    if problemas:
        return False, "; ".join(problemas)
    return True, "; ".join(partes)


def identificadores(texto):
    existen = ids_existentes()
    problemas = []
    todos = citados(texto)
    for id_ in sorted(todos):
        if id_ not in existen[id_.split("-")[0]]:
            problemas.append(f"{id_} no existe")
    for clave, prefijo in (("arquitectura", "D"), ("riesgos", "R"), ("riesgos", "LIM")):
        propios = citados(cuerpo_de(texto, clave))
        if not any(i.startswith(prefijo + "-") for i in propios):
            problemas.append(f"{clave} no cita ningún {prefijo}-")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(todos)} identificadores citados, todos existen"


def riesgos_mayores(texto):
    mayor = max(riesgos.residual(r) for r in riesgos.RIESGOS)
    debidos = sorted(r["id"] for r in riesgos.RIESGOS if riesgos.residual(r) == mayor)
    propios = citados(cuerpo_de(texto, "riesgos"))
    faltan = [i for i in debidos if i not in propios]
    if faltan:
        return False, f"con residual {mayor}, el más alto, no se nombra: " + ", ".join(faltan)
    return True, f"se nombran los de residual {mayor}: " + ", ".join(debidos)


def pruebas_que_pasan():
    r = subprocess.run([sys.executable, "-m", "pytest", "-q"], capture_output=True, text=True)
    m = re.search(r"(\d+) passed", r.stdout)
    return int(m.group(1)) if m else 0


def cifras(texto):
    citadas = CIFRA.findall(texto)
    if not citadas:
        return False, "el guion no cita ninguna cifra que comprobar"
    existen = ids_existentes()
    reales = {
        "riesgos": len(existen["R"]),
        "decisiones": len(existen["D"]),
        "limitaciones": len(existen["LIM"]),
        "ejemplos": len(EJEMPLOS),
        "ataques": len(existen["A"]),
    }
    if any(sustantivo == "pruebas" for _, sustantivo in citadas):
        reales["pruebas"] = pruebas_que_pasan()
    problemas = [f"dice {n} {s} y hay {reales[s]}" for n, s in citadas if int(n) != reales[s]]
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(citadas)} cifras citadas, todas coinciden"


def archivos_de_codigo():
    """Lo que se entrega: lo que git versiona o versionaría, sin lo que ignora."""
    r = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        capture_output=True, text=True, encoding="utf-8",
    )
    rutas = [Path(x) for x in r.stdout.splitlines()] if r.returncode == 0 else Path(".").rglob("*")
    for ruta in rutas:
        if not ruta.is_file() or IGNORAR & set(ruta.parts):
            continue
        if ruta.name == Path(__file__).name:
            continue
        if ruta.suffix in SUFIJOS:
            yield ruta


def tecnologias(texto):
    mencionadas = [t for t in TECNOLOGIAS if re.search(rf"\b{t}\b", texto, re.I)]
    if not mencionadas:
        return False, "el guion no nombra ninguna tecnología"
    codigo = "\n".join(
        r.read_text(encoding="utf-8", errors="ignore").lower() for r in archivos_de_codigo()
    )
    ausentes = [t for t in mencionadas if t.lower() not in codigo]
    if ausentes:
        return False, ", ".join(ausentes) + " no aparece en el código ni en la configuración"
    return True, "todas existen en el proyecto: " + ", ".join(mencionadas)


def diapositivas(texto):
    m = re.search(r"^## Diapositivas\n(.*)", texto, re.M | re.S)
    if not m:
        return False, "falta la sección Diapositivas"
    filas = re.findall(r"^\| (\d+) \| ([^|]+?) \| ([^|]+?) \|$", m.group(1), re.M)
    if not filas:
        return False, "la tabla de diapositivas está vacía"
    if len(filas) > MAX_DIAPOSITIVAS:
        return False, f"{len(filas)} diapositivas y el máximo es {MAX_DIAPOSITIVAS}"
    usadas = {normal(s).split()[0] for _, s, _ in filas}
    sin = [c for c in CLAVES if c not in usadas]
    if sin:
        return False, "ninguna diapositiva para: " + ", ".join(sin)
    return True, f"{len(filas)} diapositivas cubren las 5 secciones"


def demo_coincide(texto):
    """La demo del guion y la que se ensaya son la misma: mismos pasos, mismo orden."""
    from verificacion import ensayo_demo  # aquí: ensayo_demo importa de este módulo

    listados = re.findall(r"^- (PASO-\d+) (.+)$", cuerpo_de(texto, "demo"), re.M)
    if not listados:
        return False, "la sección Demo no lista pasos PASO-n"
    reales = [(p["id"], p["titulo"]) for p in ensayo_demo.PASOS]
    if len(listados) != len(reales):
        return False, f"el guion lista {len(listados)} pasos y la demo tiene {len(reales)}"
    for (id_g, t_g), (id_d, t_d) in zip(listados, reales):
        if id_g != id_d or normal(t_g.strip()) != normal(t_d):
            return False, f"{id_g} dice '{t_g.strip()}' y la demo '{id_d} {t_d}'"
    return True, f"los {len(reales)} pasos coinciden con ensayo_demo"


def pendientes_y_secretos(texto):
    if PENDIENTE.search(texto):
        return False, "quedan marcas de pendiente en el guion"
    ok, evidencia = sin_secretos(texto)
    return ok, "sin pendientes; " + evidencia if ok else evidencia


def comprobaciones(texto):
    return [
        ("GUION-1", "secciones y tiempo", secciones_y_tiempo(texto)),
        ("GUION-2", "palabras", palabras_por_seccion(texto)),
        ("GUION-3", "identificadores", identificadores(texto)),
        ("GUION-4", "riesgos mayores", riesgos_mayores(texto)),
        ("GUION-5", "cifras", cifras(texto)),
        ("GUION-6", "tecnologías", tecnologias(texto)),
        ("GUION-7", "diapositivas", diapositivas(texto)),
        ("GUION-8", "demo", demo_coincide(texto)),
        ("GUION-9", "pendientes y secretos", pendientes_y_secretos(texto)),
    ]


def main():
    if not GUION.exists():
        print(f"no existe {GUION}")
        return 1
    texto = GUION.read_text(encoding="utf-8")
    resultados = comprobaciones(texto)
    cumplidas = 0
    for id_, nombre, (ok, evidencia) in resultados:
        cumplidas += ok
        linea = f"{'PASA ' if ok else 'FALLA'} {id_} {nombre} -> {evidencia}"
        print(textwrap.fill(linea, 78, subsequent_indent="      "))
    total = len(resultados)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return 0 if cumplidas == total else 1


if __name__ == "__main__":
    sys.exit(main())
