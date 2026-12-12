"""Ejecuta la cadena un paso a la vez y muestra la forma de lo que entrega cada uno.

    python -m verificacion.diagnostico ["pregunta"]

Sirve para ver qué le entrega un componente al siguiente cuando la cadena completa
falla. Usa el modelo simulado y el índice local: no necesita clave, red ni Docker.
Muestra formas y recuentos, no el contenido completo.
"""

import logging
import sys

from servicio import cadena, logica, modelos

PREGUNTA = "¿Qué es un productor de un producto prioritario?"


def forma(valor):
    if isinstance(valor, list):
        claves = sorted({k for e in valor if isinstance(e, dict) for k in e})
        return f"lista de {len(valor)} elemento(s), claves {claves}"
    if isinstance(valor, dict):
        return f"dict con claves {sorted(valor)}"
    if isinstance(valor, tuple) and hasattr(valor, "_fields"):
        return f"{type(valor).__name__} con campos {list(valor._fields)}"
    return f"{type(valor).__name__}: {str(valor)[:45]!r}"


def paso(nombre, funcion, *args):
    try:
        resultado = funcion(*args)
    except Exception as error:
        print(f"FALLA {nombre} -> {type(error).__name__}: {error}")
        raise SystemExit(1) from None
    print(f"ok    {nombre} -> {forma(resultado)}")
    return resultado


def main(pregunta):
    modelo = modelos.ModeloSimulado()
    buscador = paso("abrir el índice", logica.obtener_buscador, modelo.nombre)
    fragmentos = paso("recuperar", cadena.recuperar, pregunta, buscador)
    prompt = paso("construir_prompt", cadena.construir_prompt, pregunta, fragmentos)
    texto = paso("generar", cadena.generar, modelo, prompt)
    paso("empaquetar", cadena.empaquetar, texto, fragmentos)


if __name__ == "__main__":
    logging.getLogger("servicio.consultas").handlers = []
    main(" ".join(sys.argv[1:]) or PREGUNTA)
