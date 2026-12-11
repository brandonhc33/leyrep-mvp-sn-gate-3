"""Ejecuta la tabla de casos contra el servicio en marcha, con un cliente HTTP real.

    python -m verificacion.cliente_externo [http://127.0.0.1:8000]
"""

import sys

import httpx2

from verificacion.casos import CASOS, ejecutar_caso


CAMPOS_DE_SALUD = ("estado", "entorno", "modelo", "modelo_activo")


class ServicioAjeno(Exception):
    """Lo que responde en la dirección no es este servicio, o no está sano."""


def comprobar_servicio(cliente):
    """Exige que /salud responda como este servicio antes de ejecutar los casos.

    Un puerto ocupado por otro programa también contesta: sin esta comprobación,
    la tabla de casos se ejecuta contra él y el registro queda con sus respuestas.
    """
    respuesta = cliente.get("/salud")
    if respuesta.status_code != 200:
        raise ServicioAjeno(f"/salud respondió con estado {respuesta.status_code}")
    try:
        datos = respuesta.json()
    except ValueError:
        datos = None
    if not isinstance(datos, dict):
        raise ServicioAjeno("/salud no devolvió un objeto JSON")
    faltan = [campo for campo in CAMPOS_DE_SALUD if campo not in datos]
    if faltan:
        raise ServicioAjeno(f"a /salud le faltan los campos {', '.join(faltan)}")
    if datos["estado"] != "ok":
        raise ServicioAjeno(f"/salud dice estado «{datos['estado']}»")
    return datos


def main(base_url):
    with httpx2.Client(base_url=base_url, timeout=5) as previo:
        comprobar_servicio(previo)
    cumplidos = 0
    with httpx2.Client(base_url=base_url, timeout=10) as cliente:
        for caso in CASOS:
            ok, estado, _ = ejecutar_caso(cliente, caso)
            veredicto = "PASA " if ok else "FALLA"
            print(
                f"{veredicto} {caso['id']} {caso['metodo']} {caso['ruta']} "
                f"-> esperado {caso['estado']}, obtenido {estado}"
            )
            cumplidos += 1 if ok else 0
    print(f"\n{cumplidos} de {len(CASOS)} casos cumplidos")
    return cumplidos == len(CASOS)


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    try:
        resultado = main(base)
    except httpx2.ConnectError:
        sys.exit(f"No se pudo conectar a {base}. Arranca el servicio.")
    except ServicioAjeno as error:
        sys.exit(f"En {base} no responde este servicio: {error}. Revisa el puerto.")
    sys.exit(0 if resultado else 1)
