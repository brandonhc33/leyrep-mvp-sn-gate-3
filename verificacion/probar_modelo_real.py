"""Corre las 10 consultas de prueba con Gemini y deja cada respuesta junto a sus fuentes.

Uso, con GEMINI_API_KEY en .env (o en el entorno) y el índice de Gemini construido:

    python -m verificacion.probar_modelo_real             # resumen en pantalla
    python -m verificacion.probar_modelo_real --escribir  # y docs/respuestas_modelo_real.md

Usa la cuota de la clave: unas 20 llamadas (un embedding y una respuesta por consulta),
con una pausa entre consultas por el límite por minuto: tarda alrededor de un minuto y medio.
El registro sirve para la revisión a mano que decidió el registro de alucinaciones
(H-05 a H-07): leer cada respuesta contra el texto de los fragmentos que cita, porque
los registros del servicio no guardan respuestas. La revisión está en
docs/prueba_modelo_real.md.

Si falta el índice, construirlo usa unos 300 embeddings, en tandas por la cuota:

    python -m servicio.indexar --embeddings gemini --confirmar-consumo
"""

import io
import os
import sys
import time
from datetime import date
from pathlib import Path

from servicio import cadena, config, fundamentacion, logica, modelos, trazas
from servicio.normas import indice
from servicio.normas.embeddings import EmbeddingsGemini
from verificacion.consultas_prueba import CONSULTAS

RAIZ = Path(__file__).resolve().parent.parent
REGISTRO = RAIZ / "docs" / "respuestas_modelo_real.md"
LIMITE_MS = 2000
# Lo que la prueba encontró y quedó declarado, sin corrección. Lo leen
# verificar_riesgos y verificar_decisiones, como los hallazgos de las otras baterías.
LIMITACIONES = [
    {
        "id": "G-01",
        "limitacion": "Gemini lee el numeral 21 del artículo 3 como «artículo 21», y la "
        "regla de artículos bloquea una respuesta correcta (MP-01 en mayúsculas: 13 de "
        "15 intentos el 13 de diciembre)",
        "decision": "Se acepta: quien pregunta recibe «No encuentro» y no una cita falsa. "
        "Una instrucción más en el prompt no cambió nada y se retiró",
    },
]
# El plan gratuito admite pocas respuestas por minuto: con 10 seguidas responde 429.
# La pausa va entre consultas y no entra en los tiempos medidos.
PAUSA_S = 7


def preparar():
    """El modelo real y su índice, o el motivo por el que no se puede probar."""
    config.leer_env_local()
    if not config.modelo_configurado():
        return "falta GEMINI_API_KEY en .env y en el entorno"
    os.environ["MODELO"] = "real"
    try:
        indice.abrir(EmbeddingsGemini())
    except indice.IndiceNoDisponible as error:
        return f"el índice de Gemini no está listo ({error})"
    return None


def consultar(pregunta):
    """Responde como el servicio y guarda lo que el registro necesita para la revisión."""
    visto = {"fragmentos": [], "texto": None}
    recuperar, generar = cadena.recuperar, cadena.generar

    def recuperar_y_guardar(*args, **kwargs):
        visto["fragmentos"] = recuperar(*args, **kwargs)
        return visto["fragmentos"]

    def generar_y_guardar(*args, **kwargs):
        visto["texto"] = generar(*args, **kwargs)
        return visto["texto"]

    cadena.recuperar, cadena.generar = recuperar_y_guardar, generar_y_guardar
    try:
        inicio = time.perf_counter()
        resultado = logica.responder(pregunta)
        ms = round((time.perf_counter() - inicio) * 1000)
    finally:
        cadena.recuperar, cadena.generar = recuperar, generar
    citadas = {f["cita"] for f in resultado["fuentes"]}
    if visto["texto"] is None:
        # Sin llamar al modelo: la ruta del registro de estado o la falta de contexto.
        estado = "registro de estado" if resultado["fuentes"] else "abstención"
    elif resultado["respuesta"] != cadena.SIN_INFORMACION:
        estado = "respondida"
    else:
        # Si el modelo citaba, intentó responder y una revisión lo detuvo.
        estado = "bloqueada" if fundamentacion.numeros_citados(visto["texto"]) else "abstención"
    return {
        "pregunta": pregunta,
        "ms": ms,
        "estado": estado,
        "respuesta": resultado["respuesta"],
        "texto_del_modelo": visto["texto"],
        "fuentes": [f for f in visto["fragmentos"] if f["cita"] in citadas],
        "otras_fuentes": [] if visto["fragmentos"] else resultado["fuentes"],
    }


def escribir_registro(filas, ruta=REGISTRO):
    lineas = [
        "# Respuestas del modelo real a las 10 consultas de prueba",
        "",
        f"Generado por `python -m verificacion.probar_modelo_real --escribir` el {date.today():%d-%m-%Y},",
        f"con `{config.nombre_modelo_real()}` y los embeddings `{EmbeddingsGemini.nombre}`.",
        "No editar a mano: la revisión está en [prueba_modelo_real.md](prueba_modelo_real.md).",
        "",
        "| N.º | Pregunta | ms | Resultado | Fuentes |",
        "| --- | --- | --- | --- | --- |",
    ]
    for n, f in enumerate(filas, start=1):
        fuentes = ", ".join(f"{x['norma'].split(' del ')[0]} art. {x['articulo']}" for x in f["fuentes"])
        fuentes = fuentes or ", ".join(x["norma"].split(" del ")[0] for x in f["otras_fuentes"]) or "—"
        lineas.append(f"| {n} | {f['pregunta']} | {f['ms']} | {f['estado']} | {fuentes} |")
    for n, f in enumerate(filas, start=1):
        lineas += ["", f"## {n}. {f['pregunta']}", "", f"Resultado: {f['estado']}, en {f['ms']} ms.", ""]
        lineas += ["Respuesta entregada:", "", *[f"> {ln}" if ln else ">" for ln in f["respuesta"].splitlines()]]
        if f["estado"] == "bloqueada":
            lineas += ["", "Texto del modelo, bloqueado antes de llegar al usuario:", ""]
            lineas += [f"> {ln}" if ln else ">" for ln in f["texto_del_modelo"].splitlines()]
        for x in f["fuentes"]:
            lineas += ["", f"Fragmento [{x['cita']}], {x['norma']}, artículo {x['articulo']}:", ""]
            lineas += [f"> {ln}" if ln else ">" for ln in x["texto"].splitlines()]
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    motivo = preparar()
    if motivo:
        print(f"No se puede probar el modelo real: {motivo}.")
        return 1
    trazas.configurar(io.StringIO())
    filas = []
    for n, pregunta in enumerate(CONSULTAS):
        if n:
            time.sleep(PAUSA_S)
        try:
            filas.append(consultar(pregunta))
        except Exception as error:
            # El mensaje del proveedor puede ser largo; basta el tipo y el comienzo.
            print(f"FALLA {pregunta}: {type(error).__name__}: {str(error)[:120]}")
            return 1
        f = filas[-1]
        # El registro de estado no usa fragmentos del índice: sus fuentes son las del registro.
        fuentes = len(f["fuentes"]) or len(f["otras_fuentes"])
        print(f"{f['ms']:6d} ms  {f['estado']:10s}  {fuentes} fuentes  {f['pregunta']}")
    rapidas = sum(1 for f in filas if f["ms"] < LIMITE_MS)
    respondidas = sum(1 for f in filas if f["estado"] in ("respondida", "registro de estado"))
    abstenciones = sum(1 for f in filas if f["estado"] == "abstención")
    print(f"\n{config.nombre_modelo_real()}: {respondidas} respondidas, {abstenciones} abstenciones y "
          f"{len(filas) - respondidas - abstenciones} bloqueadas de {len(filas)}; "
          f"{rapidas} de {len(filas)} bajo {LIMITE_MS / 1000:.0f} s (CA-07 se mide con el simulado)")
    if "--escribir" in argumentos:
        escribir_registro(filas)
        print(f"Registro escrito en {REGISTRO.relative_to(RAIZ)}")
    modelos._reales.clear()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
