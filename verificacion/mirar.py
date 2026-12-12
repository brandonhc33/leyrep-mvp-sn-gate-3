"""Muestra la respuesta del servicio a una petición, sin red.

Uso:
    python -m verificacion.mirar GET /estado/pilas
    python -m verificacion.mirar POST /consultas '{"pregunta": "¿Qué es un envase?"}'
    python -m verificacion.mirar interfaz POST /preguntar '{"pregunta": ""}'

El cuerpo es JSON; admite escapes como \\u0301. Con «interfaz» delante, la
petición va a la página, que reenvía a la API en memoria.
"""

import json
import sys

from verificacion.ejecutar_matriz import abrir_cliente


def main(argumentos):
    servicio = "api"
    if argumentos and argumentos[0] == "interfaz":
        servicio, argumentos = "interfaz", argumentos[1:]
    if len(argumentos) < 2:
        print(__doc__)
        return 2
    metodo, ruta = argumentos[0].upper(), argumentos[1]
    cuerpo = json.loads(argumentos[2]) if len(argumentos) > 2 else None
    r = abrir_cliente().request(metodo, ruta, json=cuerpo, servicio=servicio)
    print(f"estado {r.status_code}")
    try:
        print(json.dumps(r.json(), ensure_ascii=False, indent=2))
    except ValueError:
        print(r.text[:500])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
