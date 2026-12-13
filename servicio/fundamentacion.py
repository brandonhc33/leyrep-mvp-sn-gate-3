"""Reglas que buscan en una respuesta lo que los fragmentos recuperados no respaldan.

Son reglas mecánicas: ven una cifra, una norma o un artículo que no está en el
contexto, y una respuesta dada sin ningún fragmento. No ven una afirmación agregada
sin cifras, una cifra escrita con letras ni el artículo de una norma atribuido a otra
que también se recuperó. Esos casos se declaran en `verificacion/alucinaciones.py`.
"""

import re
import unicodedata
from typing import Any

# Una cifra con sus separadores de miles o decimales: 20.920, 1.000, 12,5.
CIFRA = re.compile(r"\d+(?:[.,]\d+)*")
# Una cita es [1]; Gemini también junta varias: [1, 2] o [1, 2, 4].
CITA = re.compile(r"\[\s*\d+(?:\s*,\s*\d+)*\s*\]")


def numeros_citados(texto: str) -> list[int]:
    """Los números de fragmento citados, sin repetir y en orden."""
    return sorted({int(n) for cita in CITA.findall(texto) for n in re.findall(r"\d+", cita)})
# «N°», «Nº» (que sin tildes queda «no»), «N.º» y «número», antes del número.
NUMERO_DE = r"(?:n\.?\s*(?:°|o|ro|umero)?\.?\s*)?"
NORMAS = (
    ("ley", re.compile(rf"\bley\s+{NUMERO_DE}(\d{{1,2}}\.?\d{{3}})\b")),
    (
        "ds",
        re.compile(
            rf"\b(?:d\.?\s?s\.?|decreto(?:\s+supremo)?)\s+{NUMERO_DE}(\d{{1,4}})"
            r"(?:\s*/\s*\d{4}|\s+de\s+\d{4})?"
        ),
    ),
    (
        "res",
        re.compile(
            rf"\bres(?:\.|olucion)\s*(?:ex(?:\.|enta)?\s*)?{NUMERO_DE}(\d{{1,5}})"
            r"(?:\s*/\s*\d{4}|\s+de\s+\d{4})?"
        ),
    ),
)
# «artículo 3», «art. 21», «artículos 3, 9 y 10», «artículo 3°», «artículo 1 bis».
ARTICULOS = re.compile(
    r"\bart(?:iculos?|s?\.)\s*"
    r"((?:\d+(?:°|o\b)?(?:\s*(?:bis|ter)\b)?(?:\s*(?:,|y|e|o)\s*(?=\d))?)+)"
)
NUMERO_DE_ARTICULO = re.compile(r"\d+(?:\s*(?:bis|ter))?")


def plano(texto: str) -> str:
    """Minúsculas y sin tildes, para que «Artículo» y «articulo» se lean igual."""
    sin_tildes = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in sin_tildes if not unicodedata.combining(c)).casefold()


def cifra(texto: str) -> str:
    """«20.920» y «20920» son la misma cifra; «12,5» conserva su coma."""
    return texto.replace(".", "") if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", texto) else texto


def normas_en(texto: str) -> set[tuple[str, str]]:
    """Las normas que nombra un texto, como (tipo, número): ("ds", "12")."""
    encontradas = set()
    for tipo, regla in NORMAS:
        for m in regla.finditer(plano(texto)):
            encontradas.add((tipo, m[1].replace(".", "")))
    return encontradas


def articulos_en(texto: str) -> set[str]:
    encontrados = set()
    for m in ARTICULOS.finditer(plano(texto)):
        for numero in NUMERO_DE_ARTICULO.findall(m[1]):
            encontrados.add(" ".join(numero.split()))
    return encontrados


def _sin(texto: str, reglas: list[re.Pattern]) -> str:
    for regla in reglas:
        texto = regla.sub(" ", texto)
    return texto


def problemas_de_respaldo(
    respuesta: str, fragmentos: list[dict[str, Any]], sin_informacion: str
) -> list[tuple[str, str]]:
    """Devuelve (código, detalle) por cada cosa que el contexto no respalda.

    Los códigos son sin_respaldo, norma_inventada, articulo_inventado y
    cifra_inventada. Una lista vacía no prueba que la respuesta sea fiel: solo que
    estas reglas no encontraron nada.
    """
    problemas = []
    if respuesta == sin_informacion:
        return problemas
    if not fragmentos:
        problemas.append(("sin_respaldo", "responde sin ningún fragmento"))

    # El apoyo es todo lo que el modelo recibió de cada fragmento.
    apoyo = " ".join(f"{f['norma']} artículo {f['articulo']} {f['texto']}" for f in fragmentos)
    texto = plano(respuesta)

    normas_apoyo = normas_en(apoyo)
    for norma in sorted(normas_en(respuesta) - normas_apoyo):
        problemas.append(("norma_inventada", f"{norma[0]} {norma[1]} no se recuperó"))

    articulos_apoyo = articulos_en(apoyo) | {plano(f["articulo"]) for f in fragmentos}
    for numero in sorted(articulos_en(respuesta) - articulos_apoyo):
        problemas.append(("articulo_inventado", f"artículo {numero} no está en el contexto"))

    # Las citas [n] las revisa la cadena; normas y artículos, las reglas de arriba.
    resto = _sin(texto, [CITA, ARTICULOS, *(regla for _, regla in NORMAS)])
    cifras_apoyo = {cifra(c) for c in CIFRA.findall(plano(apoyo))}
    for encontrada in dict.fromkeys(cifra(c) for c in CIFRA.findall(resto)):
        if encontrada not in cifras_apoyo:
            problemas.append(("cifra_inventada", f"{encontrada} no está en el apoyo"))
    return problemas
