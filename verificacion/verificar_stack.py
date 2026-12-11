"""Levanta la composición, comprueba que funciona completa y la apaga.

    python -m verificacion.verificar_stack

Hace siete comprobaciones y siempre apaga la composición al terminar. Los puertos
salen de la propia composición, así que respeta PUERTO_API y PUERTO_INTERFAZ.
"""

import json
import subprocess
import sys

import httpx2

from verificacion.casos import CASOS, PREGUNTA_LEY, ejecutar_caso


def compose(*args):
    r = subprocess.run(["docker", "compose", *args], capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def direccion(servicio):
    """La dirección publicada de un servicio, leída de la composición."""
    r = subprocess.run(
        ["docker", "compose", "config", "--format", "json"], capture_output=True, text=True
    )
    puerto = json.loads(r.stdout)["services"][servicio]["ports"][0]["published"]
    return f"http://127.0.0.1:{puerto}"


def ultima_linea(texto):
    lineas = [ln for ln in texto.splitlines() if ln.strip()]
    return lineas[-1][:150] if lineas else "sin mensaje"


def configuracion_valida():
    codigo, texto = compose("config", "--quiet")
    if codigo != 0:
        return False, ultima_linea(texto)
    return True, "compose.yaml es válido"


def arranca():
    codigo, texto = compose("up", "-d", "--build", "--wait", "--wait-timeout", "180")
    if codigo != 0:
        return False, ultima_linea(texto)
    return True, "docker compose up --wait terminó sin errores"


def servicios_sanos():
    _, texto = compose("ps", "--format", "json")
    filas = [json.loads(ln) for ln in texto.splitlines() if ln.startswith("{")]
    estados = {f["Service"]: f["Health"] or f["State"] for f in filas}
    ok = len(estados) >= 2 and set(estados.values()) == {"healthy"}
    return ok, f"servicios: {estados}"


def api_responde():
    api = direccion("api")
    r = httpx2.get(api + "/salud", timeout=5)
    return r.status_code == 200, f"GET {api}/salud -> {r.json()}"


def interfaz_llega_a_api():
    interfaz = direccion("interfaz")
    pagina = httpx2.get(interfaz + "/", timeout=5)
    r = httpx2.post(interfaz + "/preguntar", json={"pregunta": PREGUNTA_LEY}, timeout=15)
    fuentes = r.json().get("fuentes") if r.status_code == 200 else None
    ok = pagina.status_code == 200 and bool(fuentes)
    return ok, f"página {pagina.status_code}; POST /preguntar {r.status_code}: {r.text[:60]}"


def casos_pasan():
    with httpx2.Client(base_url=direccion("api"), timeout=10) as cliente:
        resultados = [ejecutar_caso(cliente, c) for c in CASOS]
    bien = sum(1 for ok, _, _ in resultados if ok)
    return bien == len(CASOS), f"{bien} de {len(CASOS)} casos en la API"


def baja_limpia():
    compose("down")
    _, restantes = compose("ps", "-q")
    return restantes == "", "no queda ningún contenedor del proyecto"


COMPROBACIONES = [
    ("STK-1", "compose.yaml válido", configuracion_valida),
    ("STK-2", "los servicios arrancan", arranca),
    ("STK-3", "todos los servicios sanos", servicios_sanos),
    ("STK-4", "la API responde", api_responde),
    ("STK-5", "la interfaz llega a la API", interfaz_llega_a_api),
    ("STK-6", "la tabla de casos pasa", casos_pasan),
    ("STK-7", "se apaga sin dejar restos", baja_limpia),
]


def ejecutar():
    cumplidas = 0
    try:
        for i, (id_, descripcion, prueba) in enumerate(COMPROBACIONES):
            try:
                ok, evidencia = prueba()
            except Exception as error:
                ok, evidencia = False, f"error: {error!r}"
            estado = "PASA " if ok else "FALLA"
            print(f"{estado} {id_} {descripcion} -> {evidencia}")
            cumplidas += 1 if ok else 0
            if i < 2 and not ok:
                break
    finally:
        compose("down")
    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
