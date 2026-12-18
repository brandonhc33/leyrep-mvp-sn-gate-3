"""Ejecuta una Matriz de Pruebas y deja el resultado en un registro.

Uso:
    python -m verificacion.ejecutar_matriz [--matriz matriz_pruebas]
                                           [--url http://127.0.0.1:8000]
                                           [--url-interfaz http://127.0.0.1:8080]
                                           [--escribir]

Sin --url, usa la API y la interfaz en memoria: no necesita servicio ni red, y la
interfaz reenvía las preguntas a la API en memoria. Con --url, la interfaz se
busca en --url-interfaz (por omisión, http://127.0.0.1:8080).

Tres diferencias con el ejecutor del programa, por el contrato de este servicio:
- un escenario puede llevar "servicio": "interfaz" en la petición, para probar
  la página (RF-05) además de la API;
- "fuentes" compara las normas citadas, sin repetir y en orden alfabético,
  porque aquí cada fuente es un objeto con norma, artículo y enlace;
- en memoria, un error interno vuelve como 500 y no como excepción, para que
  la regla MAT-6 lo vea.
"""

import hashlib
import importlib
import json
import sys
import time
from datetime import date
from pathlib import Path

CLASIFICACIONES = ("defecto", "expectativa", "limitacion", "entorno")
URL_INTERFAZ = "http://127.0.0.1:8080"
# Más que los 40 s que espera la interfaz: con Gemini, una respuesta puede tardar
# hasta los 30 s del servicio. Con 10 s, `gemini-3.5-flash` no alcanzaba a responder.
ESPERA_S = 45


def cargar(nombre="matriz_pruebas"):
    """Importa el módulo que define MATRIZ; sin punto, lo busca en verificacion/."""
    modulo = nombre if "." in nombre else f"verificacion.{nombre}"
    return importlib.import_module(modulo).MATRIZ


def registro_de(nombre):
    return Path("docs") / f"{nombre.rsplit('.', 1)[-1]}.md"


class Clientes:
    """Envía cada petición a la API o a la interfaz, según el escenario."""

    def __init__(self, api, interfaz):
        self.api, self.interfaz = api, interfaz

    def request(self, metodo, ruta, json=None, servicio="api"):
        cliente = self.interfaz if servicio == "interfaz" else self.api
        return cliente.request(metodo, ruta, json=json)


def abrir_cliente(url=None, url_interfaz=None):
    """Devuelve un cliente con .request(), en memoria o por red."""
    if url:
        import httpx2

        return Clientes(
            httpx2.Client(base_url=url, timeout=ESPERA_S),
            httpx2.Client(base_url=url_interfaz or URL_INTERFAZ, timeout=ESPERA_S),
        )
    from fastapi.testclient import TestClient

    import interfaz.main
    from servicio import config
    from servicio.main import app

    # Con MODELO=real, la API en memoria necesita la clave: si falta, la toma de .env.
    if config.modelo_pedido() == "real":
        config.leer_env_local()

    api = TestClient(app, raise_server_exceptions=False)

    def pedir_a_la_api_en_memoria(metodo, ruta, cuerpo=None):
        r = api.request(metodo, ruta, json=cuerpo)
        return r.status_code, r.json()

    # La interfaz llama a la API por red; en memoria, se le da la API en memoria.
    interfaz.main.pedir_a_la_api = pedir_a_la_api_en_memoria
    return Clientes(api, TestClient(interfaz.main.app, raise_server_exceptions=False))


def normas(fuentes):
    """Las normas citadas, sin repetir. Acepta fuentes como objetos o como textos."""
    if not isinstance(fuentes, list):
        return fuentes
    return sorted({f.get("norma") if isinstance(f, dict) else f for f in fuentes})


def motivos_de_falla(esperado, respuesta):
    """Devuelve por qué no se cumple lo esperado (vacía: cumple)."""
    motivos = []
    if respuesta.status_code != esperado["estado"]:
        motivos.append(f"estado {respuesta.status_code}, se esperaba {esperado['estado']}")
    for texto in esperado.get("contiene", []):
        if texto not in respuesta.text:
            motivos.append(f"falta {texto!r}")
    for texto in esperado.get("no_contiene", []):
        if texto in respuesta.text:
            motivos.append(f"no debia aparecer {texto!r}")
    if "fuentes" in esperado:
        try:
            fuentes = normas(respuesta.json().get("fuentes"))
        except ValueError:
            fuentes = None
        if fuentes != sorted(set(esperado["fuentes"])):
            motivos.append(f"fuentes {fuentes}, se esperaba {sorted(set(esperado['fuentes']))}")
    return motivos


def ejecutar(cliente, matriz):
    """Ejecuta cada escenario y devuelve su resultado."""
    resultados = []
    for e in matriz:
        p = e["peticion"]
        inicio = time.perf_counter()
        try:
            r = cliente.request(
                p["metodo"], p["ruta"], json=p.get("json"), servicio=p.get("servicio", "api")
            )
            motivos = motivos_de_falla(e["esperado"], r)
            estado = r.status_code
        except Exception as error:  # falló el entorno, no el servicio
            motivos = [f"sin respuesta: {type(error).__name__}"]
            estado = 0
        ms = round((time.perf_counter() - inicio) * 1000)
        resultados.append(
            {
                "id": e["id"],
                "tipo": e["tipo"],
                "estado": estado,
                "ms": ms,
                "resultado": "PASA" if not motivos else "FALLA",
                "motivos": motivos,
                "hallazgo": e.get("hallazgo"),
            }
        )
    return resultados


def huella(matriz):
    """Identifica la matriz: cambia si cambia cualquier escenario."""
    texto = json.dumps(matriz, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def resumen(resultados):
    pasan = sum(1 for r in resultados if r["resultado"] == "PASA")
    return pasan, len(resultados)


def imprimir(resultados):
    for r in resultados:
        print(f"{r['resultado']:5} {r['id']} {r['tipo']:8} {r['estado']:3} {r['ms']:4} ms")
        for motivo in r["motivos"]:
            print(f"      -> {motivo}")
    pasan, total = resumen(resultados)
    print(f"\nEscenarios: {pasan} de {total} cumplidos")


def describir_peticion(p):
    cuerpo = ""
    if "json" in p:
        cuerpo = " " + json.dumps(p["json"], ensure_ascii=False)
    servicio = "interfaz " if p.get("servicio") == "interfaz" else ""
    texto = f"{servicio}{p['metodo']} {p['ruta']}{cuerpo}"
    return texto if len(texto) <= 60 else texto[:57] + "..."


def describir_esperado(e):
    partes = [str(e["estado"])]
    for texto in e.get("contiene", []):
        partes.append(f"contiene {texto!r}")
    for texto in e.get("no_contiene", []):
        partes.append(f"no contiene {texto!r}")
    if "fuentes" in e:
        partes.append(f"fuentes {e['fuentes']}")
    return "; ".join(partes)


def escribir_registro(resultados, matriz, ruta):
    pasan, total = resumen(resultados)
    por_id = {e["id"]: e for e in matriz}
    lineas = [
        "# Matriz de Pruebas",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Huella de la matriz: {huella(matriz)}",
        f"Escenarios: {pasan} de {total} cumplidos",
        "",
        "| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in resultados:
        e = por_id[r["id"]]
        h = r["hallazgo"]
        hallazgo = f"{h['clasificacion']}: {h['decision']}" if h else ""
        lineas.append(
            f"| {r['id']} | {r['tipo']} | {e['escenario']} "
            f"| `{describir_peticion(e['peticion'])}` "
            f"| {describir_esperado(e['esperado'])} "
            f"| {', '.join(e['cubre'])} "
            f"| {r['resultado']} | {hallazgo} |"
        )
    ruta.parent.mkdir(exist_ok=True)
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def valor(argumentos, opcion, por_omision=None):
    if opcion in argumentos:
        return argumentos[argumentos.index(opcion) + 1]
    return por_omision


def main(argumentos):
    nombre = valor(argumentos, "--matriz", "matriz_pruebas")
    matriz = cargar(nombre)
    cliente = abrir_cliente(valor(argumentos, "--url"), valor(argumentos, "--url-interfaz"))
    resultados = ejecutar(cliente, matriz)
    imprimir(resultados)
    if "--escribir" in argumentos:
        ruta = registro_de(nombre)
        escribir_registro(resultados, matriz, ruta)
        print(f"Registro escrito en {ruta}")
    pasan, total = resumen(resultados)
    return 0 if pasan == total else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
