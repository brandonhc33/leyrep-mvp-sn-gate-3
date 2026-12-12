"""Verifica la ejecución de extremo a extremo y su bitácora.

    python -m verificacion.verificar_ejecucion

Necesita la solución en marcha (`docker compose up -d --build --wait`).
"""

import re
import sys
from pathlib import Path

import httpx2

from verificacion import ejecutar_escenarios as ee
from verificacion.cliente_externo import ServicioAjeno, comprobar_servicio
from verificacion.escenarios import ESCENARIOS

BITACORA = Path("docs/bitacora_ajustes.md")
COLUMNAS = ["Iteración", "Qué falló", "Palanca", "Cambio", "Antes", "Después", "Decisión"]
MINIMO_ESCENARIOS = 10
MINIMO_CATEGORIAS = 4
MINIMO_ITERACIONES = 2
OBLIGATORIAS = ("fuera de alcance", "error esperado", "control")
CIFRA = re.compile(r"(\d+) de (\d+)")


def escenarios_completos():
    ids = [e["id"] for e in ESCENARIOS]
    categorias = {e["categoria"] for e in ESCENARIOS}
    problemas = []
    if len(ESCENARIOS) < MINIMO_ESCENARIOS:
        problemas.append(f"hay {len(ESCENARIOS)} escenarios y se piden {MINIMO_ESCENARIOS}")
    if len(set(ids)) != len(ids):
        problemas.append("hay identificadores repetidos")
    if len(categorias) < MINIMO_CATEGORIAS:
        problemas.append(f"hay {len(categorias)} categorías y se piden {MINIMO_CATEGORIAS}")
    faltan = [c for c in OBLIGATORIAS if c not in categorias]
    if faltan:
        problemas.append(f"faltan las categorías {faltan}")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(ESCENARIOS)} escenarios en {len(categorias)} categorías"


def filas_de_la_bitacora():
    """Las filas de la tabla de iteraciones. Otras tablas del archivo no tienen siete columnas."""
    if not BITACORA.exists():
        return None
    filas = []
    for linea in BITACORA.read_text(encoding="utf-8").splitlines():
        if not linea.startswith("|"):
            continue
        celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
        if celdas[0] == "Iteración" or set(celdas[0]) <= set("-: "):
            continue
        if len(celdas) == len(COLUMNAS):
            filas.append(dict(zip(COLUMNAS, celdas, strict=True)))
    return filas


def bitacora_completa():
    filas = filas_de_la_bitacora()
    if filas is None:
        return False, f"no existe {BITACORA}"
    if len(filas) < MINIMO_ITERACIONES:
        return False, f"hay {len(filas)} iteración(es) y se piden {MINIMO_ITERACIONES}"
    problemas, mejoras = [], 0
    for f in filas:
        vacias = [c for c in COLUMNAS if not f[c]]
        antes, despues = CIFRA.search(f["Antes"]), CIFRA.search(f["Después"])
        if vacias:
            problemas.append(f"iteración {f['Iteración']}: vacío {vacias}")
        elif not (antes and despues):
            problemas.append(
                f"iteración {f['Iteración']}: Antes y Después se escriben como \"9 de 12\""
            )
        elif f["Decisión"].lower() not in ("conservar", "descartar"):
            problemas.append(
                f"iteración {f['Iteración']}: Decisión debe ser conservar o descartar"
            )
        elif f["Decisión"].lower() == "conservar" and int(despues.group(1)) > int(antes.group(1)):
            mejoras += 1
    if not problemas and mejoras == 0:
        problemas.append("ninguna iteración conservada mejoró el resultado")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(filas)} iteraciones, {mejoras} con mejora conservada"


def solucion_responde():
    """Las dos piezas responden en /salud, y la API es la de este proyecto."""
    problemas = []
    for nombre in ee.DESTINOS:
        try:
            with httpx2.Client(base_url=ee.base_de(nombre), timeout=5) as cliente:
                if nombre == "api":
                    comprobar_servicio(cliente)
                elif cliente.get("/salud").json().get("estado") != "ok":
                    problemas.append(f"{nombre}: /salud no dice estado ok")
        except ServicioAjeno as error:
            problemas.append(f"{nombre}: {error}")
        except (httpx2.HTTPError, ValueError, AttributeError):
            problemas.append(f"{nombre}: no responde")
    if problemas:
        return False, "; ".join(problemas) + " (docker compose up -d)"
    return True, "la interfaz y la API responden en /salud"


def escenarios_cumplen():
    resultados = ee.correr()
    fallan = [r["id"] for r in resultados if r["motivos"]]
    total = len(resultados)
    if fallan:
        return False, f"{total - len(fallan)} de {total}; fallan {fallan}"
    return True, f"{total} de {total} escenarios cumplidos"


def repetible_y_coherente():
    primera, segunda = ee.correr(), ee.correr()
    if ee.firma(primera) != ee.firma(segunda):
        return False, "dos corridas dieron resultados distintos"
    cumplidos = sum(1 for r in primera if not r["motivos"])
    conservadas = [
        f for f in filas_de_la_bitacora() or [] if f["Decisión"].lower() == "conservar"
    ]
    cifra = CIFRA.search(conservadas[-1]["Después"]) if conservadas else None
    if not cifra:
        return False, "la bitácora no tiene una iteración conservada"
    anotado = (int(cifra.group(1)), int(cifra.group(2)))
    real = (cumplidos, len(primera))
    if anotado != real:
        return False, (
            f"la bitácora dice {anotado[0]} de {anotado[1]} y la corrida da {real[0]} de {real[1]}"
        )
    return True, f"dos corridas iguales; {real[0]} de {real[1]} como en la bitácora"


COMPROBACIONES = [
    ("EJE-1", "escenarios completos", escenarios_completos),
    ("EJE-2", "bitácora de ajustes", bitacora_completa),
    ("EJE-3", "la solución responde", solucion_responde),
    ("EJE-4", "los escenarios se cumplen", escenarios_cumplen),
    ("EJE-5", "repetible y coherente con la bitácora", repetible_y_coherente),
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
        if id_ == "EJE-3" and not ok:
            # Sin la solución en marcha, los escenarios no tendrían a quién preguntarle.
            break
    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
