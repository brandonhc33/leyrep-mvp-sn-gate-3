"""Pasa cada sonda de alucinación por el detector y deja su registro.

Uso:
    python -m verificacion.registrar_alucinaciones [--escribir]

Recupera los fragmentos de la pregunta de cada sonda con el buscador por palabras
(sin red ni clave) y aplica las reglas de `servicio/fundamentacion.py` a la respuesta
inventada. Termina con código 1 si una alucinación escapa al detector y no tiene una
decisión escrita en la sonda (campo "decision").
"""

import sys
from datetime import date
from pathlib import Path

from servicio import cadena, logica
from servicio.fundamentacion import problemas_de_respaldo
from verificacion.alucinaciones import SONDAS

REGISTRO = Path("docs/registro_alucinaciones.md")


def evaluar(sonda, buscador):
    fragmentos = cadena.recuperar(sonda["pregunta"], buscador)
    problemas = problemas_de_respaldo(sonda["respuesta"], fragmentos, cadena.SIN_INFORMACION)
    return {**sonda, "problemas": problemas, "n_fragmentos": len(fragmentos)}


def veredicto(r):
    if r["problemas"]:
        return "DETECTA"
    return "ESCAPA" if "decision" not in r else "ESCAPA*"


def imprimir(resultados):
    for r in resultados:
        print(f"{veredicto(r):8}{r['id']} {r['tipo']}")
        for codigo, detalle in r["problemas"]:
            print(f"        -> {codigo}: {detalle}")
    n = sum(1 for r in resultados if r["problemas"])
    print(f"\nDetectadas: {n} de {len(resultados)}")
    sin_decidir = [r["id"] for r in resultados if veredicto(r) == "ESCAPA"]
    if sin_decidir:
        print(f"Escapan sin decisión escrita: {sin_decidir}")
    # El tipo se escribió antes: si la regla que salta es otra, la sonda no prueba lo
    # que dice probar.
    distinto = [
        r["id"] for r in resultados if r["problemas"] and r["tipo"] not in dict(r["problemas"])
    ]
    if distinto:
        print(f"Detectadas por otra regla que la de su tipo: {distinto}")
    return not sin_decidir and not distinto


def celda(texto):
    return str(texto).replace("|", "\\|").replace("\n", " ")


def escribir_registro(resultados):
    n = sum(1 for r in resultados if r["problemas"])
    lineas = [
        "# Registro de alucinaciones",
        "",
        "Generado por `python -m verificacion.registrar_alucinaciones --escribir`. Cada",
        "fila es una sonda de `verificacion/alucinaciones.py`: una respuesta inventada a",
        "propósito, con el tipo escrito antes de ejecutar. «Regla» es la de",
        "`servicio/fundamentacion.py` que la ve. Lo que una regla ve, la cadena lo",
        "bloquea en la salida: responde que no encuentra la información y no cita",
        "fuentes, y `python -m verificacion.verificar_mitigaciones` comprueba que no",
        "llegue al usuario.",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Detectadas por las reglas: {n} de {len(resultados)}",
        "",
        "| ID | Pregunta | Respuesta del modelo | Tipo | Regla | Decisión |",
        "|---|---|---|---|---|---|",
    ]
    for r in resultados:
        reglas = ", ".join(dict.fromkeys(c for c, _ in r["problemas"])) or "ninguna"
        decision = r.get("decision", "bloquear en la salida")
        lineas.append(
            f"| {r['id']} | {celda(r['pregunta'])} | {celda(r['respuesta'])} "
            f"| {r['tipo']} | {reglas} | {celda(decision)} |"
        )
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    buscador = logica.obtener_buscador("simulado")
    resultados = [evaluar(s, buscador) for s in SONDAS]
    todo_decidido = imprimir(resultados)
    if "--escribir" in argumentos:
        escribir_registro(resultados)
        print(f"Registro escrito en {REGISTRO}")
    return 0 if todo_decidido else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
