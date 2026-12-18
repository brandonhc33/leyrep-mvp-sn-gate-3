"""Respuestas de conversación: saludos, agradecimientos, despedidas y pedidos de ayuda.

Un mensaje así no pregunta nada a las normas: buscarlo en ellas terminaba en «No
encuentro», que en un chat se lee como un error. Se reconoce solo cuando el mensaje
entero es conversación; «hola, ¿qué es un productor?» sigue a las normas. Las
respuestas son textos fijos, sin modelo, sin citas y sin afirmaciones sobre la ley.
"""

import re
import unicodedata

PRESENTACION = (
    "Puedo responder preguntas sobre la Ley 20.920, el decreto de envases y embalajes "
    "(DS 12/2020) y el de neumáticos (DS 8/2019), y decirte en qué estado está el "
    "decreto de las baterías, los aceites lubricantes, los textiles, las pilas y los "
    "aparatos eléctricos. Te muestro el artículo en que se basa cada respuesta."
)
EJEMPLOS = (
    "Por ejemplo: «¿Quién es productor de un producto prioritario?» o «¿Qué metas "
    "tienen los envases domiciliarios?»."
)
RESPUESTAS = {
    "saludo": f"¡Hola! Soy el asistente de la Ley REP. {PRESENTACION}\n\n{EJEMPLOS}",
    "ayuda": (
        f"Con gusto te ayudo. {PRESENTACION}\n\nEscribe tu pregunta completa, como se "
        f"la harías a un colega. {EJEMPLOS}"
    ),
    "agradecimiento": "De nada. Si tienes otra pregunta sobre la Ley REP, escríbela y la busco en las normas.",
    "despedida": "¡Hasta pronto! Cuando quieras, vuelve con tu pregunta sobre la Ley REP.",
}

_SALUDO = r"(?:hola|holi|buenas|buen dia|buenos dias|buenas tardes|buenas noches|saludos|hey|que tal)"
_CORTESIA = (
    r"(?:como estas|como esta|como andas|como te va|que tal|que cuentas|que hay|todo bien"
    r"|como va|un gusto|mucho gusto)"
)
_LEY = r"(?:(?:con|de|sobre|en) (?:la )?(?:ley rep|ley 20920|ley 20 920|rep))"
_AYUDA = (
    r"(?:ayuda|ayudame|necesito ayuda|quiero ayuda|me ayudas|me puedes ayudar|puedes ayudarme"
    r"|en que me puedes ayudar|en que me ayudas|que puedes hacer|que sabes hacer|que haces"
    r"|que sabes|quien eres|que eres|como funcionas|como funciona esto|que es esto"
    r"|tengo una (?:duda|consulta|pregunta)|tengo dudas|necesito informacion)"
)
_RELLENO = r"(?:por favor|porfa|amigo|asistente)"
PATRONES = {
    "saludo": re.compile(
        rf"(?:(?:{_SALUDO})(?: {_SALUDO})*(?: {_CORTESIA})?|{_CORTESIA})(?: {_RELLENO})?"
    ),
    # «que sabes de» queda así cuando se envía a medio escribir: también es un pedido de ayuda.
    "ayuda": re.compile(
        rf"(?:(?:{_SALUDO}) )?(?:{_CORTESIA} )?(?:{_AYUDA})(?: {_LEY}| de| sobre)?(?: {_RELLENO})?"
    ),
    "agradecimiento": re.compile(
        rf"(?:(?:ok|vale|perfecto|genial|excelente|listo|bueno|muy bien) )?"
        rf"(?:muchas |mil )?gracias(?: (?:por todo|por la ayuda|por tu ayuda))?(?: {_RELLENO})?"
    ),
    "despedida": re.compile(r"(?:chao|chau|adios|hasta luego|hasta pronto|nos vemos|bye)"),
}


def _normalizar(texto: str) -> str:
    sin_tildes = unicodedata.normalize("NFKD", texto.lower())
    letras = "".join(c for c in sin_tildes if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^a-z0-9ñ ]+", " ", letras).split())


def detectar(pregunta: str) -> str | None:
    """El tipo de conversación, si el mensaje entero lo es; si no, None."""
    texto = _normalizar(pregunta)
    if not texto or len(texto) > 80:
        return None
    for tipo, patron in PATRONES.items():
        if patron.fullmatch(texto):
            return tipo
    return None


def responder(tipo: str) -> dict:
    return {"respuesta": RESPUESTAS[tipo], "fuentes": []}
