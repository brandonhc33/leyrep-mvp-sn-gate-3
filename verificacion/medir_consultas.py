"""Mide las 10 consultas de prueba: CA-07 (tiempos) y, con un archivo, CA-08 (registros).

Uso:
    python -m verificacion.medir_consultas [--url http://127.0.0.1:8000]
                                           [--registros archivo.log]

Sin --url mide en memoria, con el modelo simulado y con el índice abierto antes de
medir, como hace el servicio al arrancar. Con --url mide el servicio en marcha, que
debe estar atendiendo con el modelo simulado. Con --registros revisa además un archivo
de registros (por ejemplo, la salida de `docker compose logs api`) y comprueba que
ninguna línea traiga el texto completo de una pregunta.

CA-07: al menos 9 de las 10 consultas responden en menos de 2 segundos.
CA-08: ninguna línea del registro contiene el texto completo de una pregunta.
"""

import os
import sys
import time
from pathlib import Path

from verificacion.consultas_prueba import CONSULTAS
from verificacion.ejecutar_matriz import abrir_cliente, valor

LIMITE_MS = 2000
MINIMO = 9


def preparar_en_memoria():
    """El modelo simulado y el índice listo, como al arrancar el servicio."""
    os.environ["MODELO"] = "simulado"
    from servicio import logica, modelos

    logica.obtener_buscador(modelos.elegir_modelo().nombre)


def medir(cliente):
    filas = []
    for pregunta in CONSULTAS:
        inicio = time.perf_counter()
        r = cliente.request("POST", "/consultas", json={"pregunta": pregunta})
        ms = round((time.perf_counter() - inicio) * 1000)
        fuentes = len(r.json().get("fuentes", [])) if r.status_code == 200 else 0
        filas.append({"pregunta": pregunta, "estado": r.status_code, "ms": ms, "fuentes": fuentes})
    return filas


def tiempos(filas):
    rapidas = sum(1 for f in filas if f["estado"] == 200 and f["ms"] < LIMITE_MS)
    lenta = max(f["ms"] for f in filas)
    ok = rapidas >= MINIMO
    return ok, (
        f"{rapidas} de {len(filas)} bajo {LIMITE_MS / 1000:.0f} s (se piden {MINIMO}); "
        f"la más lenta, {lenta} ms"
    )


def registros_sin_preguntas(ruta):
    try:
        lineas = Path(ruta).read_text(encoding="utf-8").splitlines()
    except OSError:
        return False, f"no se pudo leer {ruta}"
    if not lineas:
        return False, f"{ruta} está vacío: la comprobación no prueba nada"
    con_pregunta = [ln for ln in lineas if any(p in ln for p in CONSULTAS)]
    if con_pregunta:
        return False, f"{len(con_pregunta)} línea(s) con el texto de una pregunta"
    return True, f"{len(lineas)} líneas en {ruta}, ninguna con el texto de una pregunta"


def main(argumentos):
    url = valor(argumentos, "--url")
    ruta_registros = valor(argumentos, "--registros")
    if url is None:
        preparar_en_memoria()
    cliente = abrir_cliente(url)
    if url is None:
        # En memoria, las trazas del servicio no se mezclan con la medición.
        import io

        from servicio import trazas

        trazas.configurar(io.StringIO())
    else:
        activo = cliente.request("GET", "/salud").json().get("modelo_activo")
        if activo != "simulado":
            print(f"FALLA el servicio atiende con {activo!r}: CA-07 se mide con el simulado")
            return 1
    filas = medir(cliente)
    for f in filas:
        print(f"{f['ms']:6} ms  {f['estado']}  {f['fuentes']} fuente(s)  {f['pregunta']}")
    comprobaciones = [("CA-07", "tiempos", tiempos(filas))]
    if ruta_registros:
        comprobaciones.append(("CA-08", "registros", registros_sin_preguntas(ruta_registros)))
    print(f"\nMedido {'en ' + url if url else 'en memoria'}:")
    for id_, nombre, (ok, detalle) in comprobaciones:
        print(f"{'PASA ' if ok else 'FALLA'} {id_} {nombre} -> {detalle}")
    return 0 if all(ok for _, _, (ok, _) in comprobaciones) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
