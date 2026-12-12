"""Ejecuta los escenarios de extremo a extremo contra la solución en marcha.

    python -m verificacion.ejecutar_escenarios [--destino interfaz|api] [--dos-veces]

Por omisión pregunta por la interfaz, como lo haría una persona. `--destino api` sirve
para diagnosticar: si el resultado cambia, la falla está en la interfaz. Las
direcciones se leen de la composición, así que respetan `PUERTO_API` y
`PUERTO_INTERFAZ`.
"""

import sys
import time

import httpx2

from verificacion.escenarios import ESCENARIOS
from verificacion.verificar_stack import direccion

# Cada destino con el servicio de la composición que lo publica y su ruta de entrada.
DESTINOS = {
    "interfaz": ("interfaz", "/preguntar"),
    "api": ("api", "/consultas"),
}
ESPERA_SEGUNDOS = 15


def base_de(destino):
    return direccion(DESTINOS[destino][0])


def enviar(base, pregunta, destino):
    """La pregunta viaja en el cuerpo de un POST por los dos caminos."""
    return httpx2.post(
        base + DESTINOS[destino][1], json={"pregunta": pregunta}, timeout=ESPERA_SEGUNDOS
    )


def nombre_de(fuente):
    """«Norma, artículo N», o solo la norma si la fuente no tiene artículo."""
    if fuente.get("articulo"):
        return f"{fuente['norma']}, artículo {fuente['articulo']}"
    return fuente["norma"]


def evaluar(escenario, respuesta):
    """Devuelve los motivos por los que no se cumple (vacía: pasa)."""
    motivos = []
    if respuesta.status_code != escenario["estado"]:
        motivos.append(f"estado {respuesta.status_code}, se esperaba {escenario['estado']}")
    texto = respuesta.text
    for esperado in escenario["contiene"]:
        if esperado not in texto:
            motivos.append(f"falta {esperado!r}")
    for prohibido in escenario.get("no_contiene", []):
        if prohibido in texto:
            motivos.append(f"no debía aparecer {prohibido!r}")
    if "fuentes" not in escenario and "sin_fuentes_de" not in escenario:
        return motivos
    try:
        fuentes = respuesta.json().get("fuentes")
        citadas = [nombre_de(f) for f in fuentes]
    except (ValueError, AttributeError, TypeError, KeyError):
        return motivos + ["la respuesta no trae una lista de fuentes"]
    if "fuentes" in escenario:
        esperadas = escenario["fuentes"]
        if not esperadas and citadas:
            motivos.append(f"fuentes {citadas}, se esperaba ninguna")
        for esperada in esperadas:
            if esperada not in citadas:
                motivos.append(f"no cita {esperada!r}; cita {citadas}")
    for norma in escenario.get("sin_fuentes_de", []):
        if any(f["norma"] == norma for f in fuentes):
            motivos.append(f"no debía citar {norma!r}; cita {citadas}")
    return motivos


def correr(destino="interfaz"):
    """Ejecuta todos los escenarios; devuelve un resultado por cada uno."""
    base = base_de(destino)
    resultados = []
    for e in ESCENARIOS:
        inicio = time.perf_counter()
        try:
            respuesta = enviar(base, e["pregunta"], destino)
            motivos = evaluar(e, respuesta)
            estado, cuerpo = respuesta.status_code, respuesta.text
        except httpx2.HTTPError as error:
            motivos = [f"sin respuesta: {type(error).__name__}"]
            estado, cuerpo = 0, ""
        ms = round((time.perf_counter() - inicio) * 1000)
        resultados.append({
            "id": e["id"], "categoria": e["categoria"], "estado": estado, "ms": ms,
            "motivos": motivos, "cuerpo": cuerpo, "descripcion": e["descripcion"],
        })
    return resultados


def imprimir(resultados):
    for r in resultados:
        marca = "PASA " if not r["motivos"] else "FALLA"
        print(
            f"{marca} {r['id']} {r['categoria']:<16} {r['estado']:>3} "
            f"{r['ms']:>4} ms  {r['descripcion']}"
        )
        for motivo in r["motivos"]:
            print(f"      -> {motivo}")
    cumplidos = sum(1 for r in resultados if not r["motivos"])
    print(f"\n{cumplidos} de {len(resultados)} escenarios cumplidos")
    return cumplidos == len(resultados)


def firma(resultados):
    """Lo que debe repetirse igual en dos corridas: estado y motivos."""
    return [(r["id"], r["estado"], tuple(r["motivos"])) for r in resultados]


if __name__ == "__main__":
    destino = "interfaz"
    if "--destino" in sys.argv:
        destino = sys.argv[sys.argv.index("--destino") + 1]
    if destino not in DESTINOS:
        sys.exit(f"Destino desconocido: {destino}. Usa interfaz o api.")
    primera = correr(destino)
    todo_bien = imprimir(primera)
    if "--dos-veces" in sys.argv:
        igual = firma(primera) == firma(correr(destino))
        print("Segunda corrida: " + ("mismos resultados" if igual else "RESULTADOS DISTINTOS"))
        todo_bien = todo_bien and igual
    sys.exit(0 if todo_bien else 1)
