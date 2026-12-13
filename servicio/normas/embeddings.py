"""Embeddings: uno local por palabras, sin clave ni red, y el de Gemini.

El local compara palabras, no significado. Sirve para probar y demostrar el servicio
completo sin depender de la red; no reemplaza a Gemini.
"""

import hashlib
import math
import re
import sys
import time
import unicodedata

from servicio import config

PALABRAS_VACIAS = frozenset(
    "a al ante como con cual cuales cuando de del desde donde el ella en entre es esta este esto "
    "estos han hasta la las le les lo los mas mi mis no o para pero por que quien quienes se segun "
    "ser si sin sobre son su sus un una uno unos y ya".split()
)


LARGO_MINIMO_RAIZ = 3
# Del más largo al más corto: se quita solo el primero que calce.
TERMINACIONES = (
    "aciones", "imientos", "amientos", "imiento", "amiento", "acion",
    "es", "ar", "er", "ir", "an", "en", "a", "e", "o",
)


def raiz(palabra: str) -> str:
    """Acerca el plural al singular y un verbo a sus derivados. No es un análisis del idioma.

    «sanciones» y «sanción» quedan en «sancion»; «fiscaliza», «fiscalizar» y
    «fiscalización», en «fiscaliz». «producto» y «productor» siguen siendo distintas.
    """
    if palabra.endswith("s") and not palabra.endswith("es") and len(palabra) > LARGO_MINIMO_RAIZ:
        palabra = palabra[:-1]
    for final in TERMINACIONES:
        if palabra.endswith(final) and len(palabra) - len(final) >= LARGO_MINIMO_RAIZ:
            return palabra[: -len(final)]
    return palabra


def palabras(texto: str) -> list[str]:
    sin_tildes = unicodedata.normalize("NFKD", texto.lower())
    limpio = "".join(c for c in sin_tildes if not unicodedata.combining(c))
    return [raiz(p) for p in re.findall(r"[a-z0-9]+", limpio) if p not in PALABRAS_VACIAS]


class EmbeddingsDePalabras:
    """Cada palabra suma en una posición fija; textos con palabras comunes quedan cerca."""

    nombre = "local/palabras-v4"
    carpeta = "palabras-v4"
    dimensiones = 32768
    # Sin costo: el servicio puede construir este índice solo, al arrancar.
    gratis = True
    # Distancia coseno máxima para considerar que un fragmento trata de la pregunta.
    # Con tres normas, las 17 preguntas cubiertas de `verificacion/medir_umbral.py` quedaron
    # entre 0,41 y 0,76 y las 8 ajenas entre 0,80 (0,802 la más cercana) y 1,00. El margen
    # es estrecho: hay que medirlo de nuevo cuando cambie el corpus o este módulo.
    umbral_distancia = 0.80

    def posicion(self, palabra: str) -> int:
        numero = int.from_bytes(hashlib.sha256(palabra.encode()).digest()[:4], "big")
        return numero % self.dimensiones

    def _vector(self, texto: str) -> list[float]:
        conteos: dict[int, int] = {}
        for palabra in palabras(texto):
            posicion = self.posicion(palabra)
            conteos[posicion] = conteos.get(posicion, 0) + 1
        vector = [0.0] * self.dimensiones
        for posicion, veces in conteos.items():
            vector[posicion] = 1 + math.log(veces)
        norma = math.sqrt(sum(v * v for v in vector))
        if not norma:
            # Un vector nulo no tiene dirección que comparar.
            vector[0] = norma = 1.0
        return [v / norma for v in vector]

    def embed_documents(self, textos: list[str]) -> list[list[float]]:
        return [self._vector(t) for t in textos]

    def embed_query(self, texto: str) -> list[float]:
        return self._vector(texto)


class EmbeddingsGemini:
    """Embeddings de Gemini. Cada llamada usa la red, la clave y cuota."""

    nombre = "models/gemini-embedding-001"
    carpeta = "gemini-embedding-001"
    dimensiones = 3072
    gratis = False
    # Con significado no hay un corte medido todavía: decide el modelo y la revisión de citas.
    umbral_distancia = None

    def __init__(self) -> None:
        self._cliente = None

    def _obtener(self):
        if self._cliente is None:
            # Se importa aquí para que el modo simulado no dependa de este conector.
            from langchain_google_genai import GoogleGenerativeAIEmbeddings

            self._cliente = GoogleGenerativeAIEmbeddings(
                model=self.nombre,
                output_dimensionality=self.dimensiones,
                google_api_key=config.clave_modelo(),
                client_args={"timeout": 30},
            )
        return self._cliente

    def embed_documents(self, textos: list[str], *, dormir=time.sleep) -> list[list[float]]:
        """Solo se usa al construir el índice: si se agota la cuota del minuto, espera.

        Una consulta usa embed_query, que nunca espera: falla y el servicio lo dice.
        """
        for intento in range(ESPERAS_POR_CUOTA + 1):
            try:
                return self._obtener().embed_documents(textos)
            except Exception as error:
                espera = espera_por_cuota(error)
                if espera is None or intento == ESPERAS_POR_CUOTA:
                    raise
                print(f"Cuota por minuto de Gemini agotada: espero {espera:.0f} s.", file=sys.stderr, flush=True)
                dormir(espera)
        raise AssertionError("inalcanzable")

    def embed_query(self, texto: str) -> list[float]:
        return self._obtener().embed_query(texto)


# El plan gratuito de Gemini admite 100 embeddings por minuto y el corpus tiene 300
# fragmentos: construir el índice de una vez agota la cuota a la tercera parte.
ESPERAS_POR_CUOTA = 5
ESPERA_MAXIMA = 65


def espera_por_cuota(error: Exception) -> float | None:
    """Los segundos que pide esperar un error de cuota; None si el error es otro."""
    texto = str(error)
    if "RESOURCE_EXHAUSTED" not in texto:
        return None
    pedido = re.search(r"retry in ([\d.]+)s", texto)
    return min(float(pedido.group(1)) + 1, ESPERA_MAXIMA) if pedido else ESPERA_MAXIMA
