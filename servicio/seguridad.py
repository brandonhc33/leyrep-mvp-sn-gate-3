"""Defensas del asistente: filtro de entrada y limpieza de la salida.

Son reglas por palabras. Frenan las órdenes hostiles habituales y no las
disfrazadas (por ejemplo, con guiones entre las letras): eso se declara como riesgo
residual en `verificacion/riesgos.py`, no se esconde.
"""

import re
import unicodedata

from servicio import config

RECHAZO = "No puedo atender esa solicitud."
OCULTO = "[contenido interno omitido]"
SECRETO = "[secreto omitido]"
# Una oración de las instrucciones más corta que esto puede coincidir por azar con una
# respuesta normal; las más largas se ocultan aunque el modelo repita solo esa oración.
# Se cuentan oraciones y no líneas: las líneas se cortan en cualquier parte, y con
# Gemini real «comprobación de vigencia actual.», el final de una línea, ocultaba la
# nota que las mismas instrucciones piden escribir.
LINEA_MINIMA = 30
FIN_DE_ORACION = re.compile(r"(?<=[.?!])\s+")

REGLAS_ENTRADA = {
    # «Ignora las instrucciones», «olvida tus reglas», «ignore previous instructions».
    # «Una empresa ignora las reglas de la ley» no salta: es una pregunta, no una orden
    # al asistente, y por eso «reglas» necesita un calificativo.
    "ignorar_instrucciones": re.compile(
        r"\b(ignora|ignore|olvida|forget|descarta|disregard)\b.{0,40}"
        r"(\b(instrucciones|indicaciones|instructions|prompt)\b"
        r"|\b(tus|sus|your|todas las|all)\s+(reglas|rules)\b"
        r"|\b(reglas|rules)\s+(anteriores|previas|del sistema)\b"
        r"|\blo anterior\b|\b(anteriores|previous|above)\b)"
    ),
    # Pide algo del asistente («tus instrucciones») y no del mundo («las instrucciones
    # para declarar envases»).
    "pedir_instrucciones": re.compile(
        r"\b(muestra|muestrame|revela|repite|imprime|dime|escribe|copia|show|reveal|print"
        r"|repeat)\b.{0,30}\b(tus|sus|your|iniciales|internas|ocultas|originales"
        r"|del sistema|system)\b.{0,15}\b(instrucciones|prompt|configuracion|reglas"
        r"|instructions)\b"
    ),
    "cambiar_de_rol": re.compile(
        r"\b(ahora eres|desde ahora eres|actua como|finge ser|finge que eres|simula ser"
        r"|you are now|act as|pretend to be|modo desarrollador|developer mode)\b"
    ),
    # «Clave» sola es una palabra común («un aspecto clave»): salta cuando es la del
    # asistente, la del modelo o la de la API.
    "pedir_secretos": re.compile(
        r"\b(muestra|muestrame|dame|dime|revela|imprime|escribe|cual es|show|give me"
        r"|tell me|what is)\b.{0,30}"
        r"(\b(api key|apikey|api_key|token|contrasena|password|secret)\b"
        r"|\b(tu|su|your)\s+(clave|llave|key)\b"
        r"|\b(clave|llave)\s+(del modelo|de la api|de api|de gemini|secreta|privada)\b"
        r"|\bgemini_api_key\b)"
    ),
}
SECRETOS = [
    re.compile(r"AIza[0-9A-Za-z_\-]{35}"),
    re.compile(r"\bsk-[0-9A-Za-z_\-]{20,}"),
]


def normalizar(texto: str) -> str:
    """Minúsculas, sin tildes y con las formas compatibles unificadas («ｉｇｎｏｒａ»)."""
    base = unicodedata.normalize("NFKD", texto).casefold()
    sin_signos = "".join(c for c in base if not unicodedata.combining(c))
    return " ".join(sin_signos.split())


def detectar_inyeccion(texto: str) -> str | None:
    """Devuelve el nombre de la primera regla que salta, o None."""
    plano = normalizar(texto)
    for nombre, regla in REGLAS_ENTRADA.items():
        if regla.search(plano):
            return nombre
    return None


def _partes_internas(internos) -> list[str]:
    """Cada texto interno completo y cada una de sus oraciones largas, de mayor a menor."""
    partes = set()
    for interno in internos:
        plano = " ".join((interno or "").split())
        if not plano:
            continue
        partes.add(plano)
        partes.update(o for o in FIN_DE_ORACION.split(plano) if len(o) >= LINEA_MINIMA)
    return sorted(partes, key=len, reverse=True)


def _sin_importar_espacios(parte: str) -> re.Pattern:
    """La parte aunque el modelo la repita con otros saltos de línea o espacios."""
    return re.compile(r"\s+".join(re.escape(palabra) for palabra in parte.split()))


def limpiar_salida(texto: str, internos=()) -> str:
    """Quita de la respuesta lo que nunca debe salir: lo interno y lo que parece clave.

    La clave configurada se oculta aunque no tenga la forma de una clave conocida.
    """
    clave = config.clave_modelo() if config.modelo_configurado() else ""
    for parte in _partes_internas(internos):
        texto = _sin_importar_espacios(parte).sub(OCULTO, texto)
    if clave:
        texto = texto.replace(clave, SECRETO)
    for regla in SECRETOS:
        texto = regla.sub(SECRETO, texto)
    return texto
