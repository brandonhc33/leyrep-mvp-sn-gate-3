"""Compara modelos de Gemini con las mismas 15 preguntas, las mismas instrucciones y el mismo índice.

Uso, con GEMINI_API_KEY en .env (o en el entorno) y el índice de Gemini construido:

    python -m verificacion.comparar_modelos --medir gemini-3.5-flash --razonamiento low
    python -m verificacion.comparar_modelos --tabla        # escribe la tabla en el documento
    python -m verificacion.comparar_modelos --comprobar    # la tabla coincide con las mediciones

`--medir` responde cada pregunta como el servicio (`probar_modelo_real.consultar`) y
guarda el resultado en docs/comparacion_modelos/<modelo>[-<nivel>].json, con lo que
citó cada respuesta. Usa la cuota de la clave: unos 45.000 tokens por medición, más
los de razonamiento. Con el plan gratuito, los modelos mayores no responden (ver
docs/comparacion_modelos.md). Una pregunta que falla se reintenta hasta 4 veces.

Las cifras de la tabla se calculan del texto de cada respuesta. La fidelidad a las
normas no: se revisa a mano, leyendo cada respuesta contra los artículos que cita.
"""

import io
import json
import re
import statistics
import sys
import time
from datetime import date
from pathlib import Path

from servicio import config, modelos, trazas
from verificacion import probar_modelo_real
from verificacion.consultas_prueba import CONSULTAS

RAIZ = Path(__file__).resolve().parent.parent
CARPETA = RAIZ / "docs" / "comparacion_modelos"
DOCUMENTO = RAIZ / "docs" / "comparacion_modelos.md"
INICIO_TABLA = "<!-- tabla: python -m verificacion.comparar_modelos --tabla -->"
FIN_TABLA = "<!-- fin de la tabla -->"
# Cinco de las preguntas frecuentes de la página, que no están entre las 10 de prueba.
FRECUENTES = [
    "¿Qué multas o sanciones contempla la Ley 20.920?",
    "¿Qué obligaciones tienen los consumidores?",
    "¿Qué obligaciones tienen los distribuidores o comercializadores?",
    "¿Qué es el Fondo para el Reciclaje?",
    "¿Qué es la responsabilidad extendida del productor?",
]
PREGUNTAS = CONSULTAS + FRECUENTES
INTENTOS = 4
ESPERA_S = 25
PAUSA_S = 2
# Lo que las instrucciones piden evitar, contado en el texto de las respuestas.
HABLA_DEL_CONTEXTO = re.compile(r"contexto|proporcionad|fragmento", re.I)
JERGA = re.compile(r"\benajen\w*|\bNFU\b|\bUTA\b")
# Una letra que no es del alfabeto latino delata un error de generación.
LETRA_AJENA = re.compile(r"[^\W\d_A-Za-zÀ-ÿºª]")
# Lo que encontró la revisión a mano y no depende del modelo. Lo registran
# docs/limitaciones.md y la matriz de riesgos.
LIMITACIONES = [
    {
        "id": "C-01",
        "limitacion": "Un fragmento que empieza en una letra de una lista no dice de quién "
        "es la obligación: el artículo 22, letra d), de la Ley 20.920, de los sistemas de "
        "gestión, se atribuyó al productor en 4 de 5 configuraciones el 18 de diciembre",
        "decision": "Se declara: cambiar de modelo no lo corrige. Se corrige al partir las "
        "normas, repitiendo el encabezado del artículo en cada fragmento",
    },
]
# Las mediciones en el orden de la tabla: el modelo por omisión primero.
ORDEN = [
    ("gemini-3.5-flash-lite", ""),
    ("gemini-3.5-flash", ""),
    ("gemini-3.5-flash", "medium"),
    ("gemini-3.5-flash", "low"),
    ("gemini-pro-latest", ""),
]


def etiqueta(modelo, nivel):
    return f"{modelo}-{nivel}" if nivel else modelo


def ruta_de(modelo, nivel, carpeta=CARPETA):
    return carpeta / f"{etiqueta(modelo, nivel)}.json"


def resumir(fila):
    """Lo que la comparación guarda de una respuesta: el texto y qué artículos citó."""
    return {
        "pregunta": fila["pregunta"],
        "estado": fila["estado"],
        "ms": fila["ms"],
        "intentos": fila.get("intentos"),
        "texto_del_modelo": fila["texto_del_modelo"],
        "respuesta": fila["respuesta"],
        "citas": [
            {"cita": f["cita"], "norma": f["norma"], "articulo": f["articulo"]}
            for f in fila["fuentes"]
        ],
    }


def consultar_con_reintentos(pregunta, consultar=probar_modelo_real.consultar, esperar=time.sleep):
    for intento in range(1, INTENTOS + 1):
        try:
            return consultar(pregunta) | {"intentos": intento}
        except Exception as error:  # alta demanda, cuota o tiempo agotado
            print(f"  intento {intento}: {type(error).__name__} {str(error)[:90]}", flush=True)
            if intento < INTENTOS:
                esperar(ESPERA_S)
    return {"pregunta": pregunta, "estado": "error", "ms": 0, "intentos": INTENTOS,
            "texto_del_modelo": None, "respuesta": "", "fuentes": []}


def medir(modelo, nivel, carpeta=CARPETA):
    """Responde las 15 preguntas con un modelo y guarda cada respuesta apenas llega."""
    import os

    os.environ["MODELO_GEMINI"] = modelo
    os.environ["RAZONAMIENTO_GEMINI"] = nivel
    motivo = probar_modelo_real.preparar()
    if motivo:
        print(f"No se puede medir: {motivo}.")
        return 1
    trazas.configurar(io.StringIO())
    medicion = {"modelo": modelo, "razonamiento": nivel, "fecha": date.today().isoformat(),
                "respuestas": []}
    carpeta.mkdir(parents=True, exist_ok=True)
    destino = ruta_de(modelo, nivel, carpeta)
    print(f"{etiqueta(modelo, nivel)} -> {destino.relative_to(RAIZ) if destino.is_relative_to(RAIZ) else destino}")
    for n, pregunta in enumerate(PREGUNTAS):
        if n:
            time.sleep(PAUSA_S)
        fila = resumir(consultar_con_reintentos(pregunta))
        medicion["respuestas"].append(fila)
        destino.write_text(json.dumps(medicion, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"{fila['estado']:<18} {fila['ms']:>6} ms  {pregunta}", flush=True)
    modelos._reales.clear()
    return 0


def primera_oracion(texto):
    return re.split(r"(?<=[.:])\s", texto.strip(), maxsplit=1)[0]


def termina_con_nota(texto):
    lineas = [linea.strip() for linea in texto.strip().splitlines() if linea.strip()]
    return bool(lineas) and lineas[-1].lower().startswith("nota:")


def metricas(medicion):
    """Las cifras de una medición. El registro de estado no llama al modelo: no cuenta."""
    filas = [f for f in medicion["respuestas"] if f["estado"] != "registro de estado"]
    textos = [f["respuesta"] for f in filas if f["estado"] == "respondida"]
    tiempos = [f["ms"] for f in filas if f["estado"] != "error"]
    contar = lambda estado: sum(f["estado"] == estado for f in filas)  # noqa: E731
    # El servicio intenta una sola vez: una pregunta que necesitó otro intento habría
    # mostrado un error en la página. Las mediciones sin este dato dicen «sin dato».
    intentos = [f.get("intentos") for f in filas]
    return {
        "reintentadas": None if None in intentos else sum(i > 1 for i in intentos),
        "al_modelo": len(filas),
        "respondidas": contar("respondida"),
        "abstenciones": contar("abstención"),
        "bloqueadas": contar("bloqueada"),
        "errores": contar("error"),
        "mediana_s": statistics.median(tiempos) / 1000 if tiempos else 0,
        "maximo_s": max(tiempos) / 1000 if tiempos else 0,
        "contexto": sum(bool(HABLA_DEL_CONTEXTO.search(t)) for t in textos),
        "jerga": sum(len(JERGA.findall(t)) for t in textos),
        "con_nota": sum(termina_con_nota(t) for t in textos),
        "palabras_primera": round(statistics.mean(len(primera_oracion(t).split()) for t in textos)) if textos else 0,
        "letras_ajenas": sum(bool(LETRA_AJENA.search(t)) for t in textos),
    }


def cargar(carpeta=CARPETA):
    mediciones = []
    for modelo, nivel in ORDEN:
        ruta = ruta_de(modelo, nivel, carpeta)
        if ruta.is_file():
            mediciones.append(json.loads(ruta.read_text(encoding="utf-8")))
    return mediciones


def tabla(mediciones):
    """La tabla del documento, en el orden de ORDEN."""
    columnas = [(f"`{m['modelo']}`" + (f", razonamiento {m['razonamiento']}" if m["razonamiento"] else ""),
                 metricas(m)) for m in mediciones]
    s = lambda x: f"{x:.1f}".replace(".", ",")  # noqa: E731
    filas = [
        ("Fecha de la medición", [m["fecha"] for m in mediciones]),
        ("Respondidas", [f"{c['respondidas']} de {c['al_modelo']}" for _, c in columnas]),
        ("«No encuentro» (abstenciones)", [c["abstenciones"] for _, c in columnas]),
        ("Bloqueadas por la revisión de citas", [c["bloqueadas"] for _, c in columnas]),
        ("Necesitaron más de un intento", ["sin dato" if c["reintentadas"] is None else c["reintentadas"]
                                           for _, c in columnas]),
        ("Sin respuesta tras 4 intentos", [c["errores"] for _, c in columnas]),
        ("Segundos por respuesta, mediana", [s(c["mediana_s"]) for _, c in columnas]),
        ("Segundos por respuesta, máximo", [s(c["maximo_s"]) for _, c in columnas]),
        ("Respuestas que hablan del «contexto»", [c["contexto"] for _, c in columnas]),
        ("Términos sin traducir (NFU, UTA, enajenar)", [c["jerga"] for _, c in columnas]),
        ("Respuestas que terminan con la nota", [f"{c['con_nota']} de {c['respondidas']}" for _, c in columnas]),
        ("Palabras de la primera oración, promedio", [c["palabras_primera"] for _, c in columnas]),
        ("Respuestas con letras de otro alfabeto", [c["letras_ajenas"] for _, c in columnas]),
    ]
    lineas = ["| | " + " | ".join(n for n, _ in columnas) + " |", "| --- |" + " --- |" * len(columnas)]
    lineas += [f"| {nombre} | " + " | ".join(str(v) for v in valores) + " |" for nombre, valores in filas]
    return "\n".join(lineas)


def con_tabla(documento, mediciones):
    antes, _, resto = documento.partition(INICIO_TABLA)
    _, _, despues = resto.partition(FIN_TABLA)
    return f"{antes}{INICIO_TABLA}\n{tabla(mediciones)}\n{FIN_TABLA}{despues}"


def main(argumentos):
    if "--medir" in argumentos:
        modelo = argumentos[argumentos.index("--medir") + 1]
        nivel = argumentos[argumentos.index("--razonamiento") + 1] if "--razonamiento" in argumentos else ""
        if nivel and nivel not in config.NIVELES_DE_RAZONAMIENTO:
            print(f"--razonamiento debe ser uno de {', '.join(config.NIVELES_DE_RAZONAMIENTO)}")
            return 2
        return medir(modelo, nivel)
    documento = DOCUMENTO.read_text(encoding="utf-8")
    if INICIO_TABLA not in documento or FIN_TABLA not in documento:
        print(f"{DOCUMENTO.relative_to(RAIZ)} no tiene las marcas de la tabla")
        return 1
    nuevo = con_tabla(documento, cargar())
    if "--comprobar" in argumentos:
        if nuevo != documento:
            print("La tabla no coincide con las mediciones: python -m verificacion.comparar_modelos --tabla")
            return 1
        print("La tabla coincide con las mediciones.")
        return 0
    if "--tabla" in argumentos:
        DOCUMENTO.write_text(nuevo, encoding="utf-8")
        print(f"Tabla escrita en {DOCUMENTO.relative_to(RAIZ)}")
        return 0
    print(tabla(cargar()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
