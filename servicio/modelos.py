"""Modelos que redactan la respuesta: uno simulado, por omisión, Gemini y su respaldo.

El simulado no entiende la pregunta: copia el comienzo de cada fragmento que recibe
y lo cita. Sirve para probar y demostrar toda la cadena sin clave, red ni costo.
"""

import json
import re

from servicio import config
from servicio.cadena import Modelo, Prompt

LARGO_EXTRACTO = 200
INTENTOS = 1
# Sin un límite, una llamada colgada dejaría la petición esperando sin respuesta.
LIMITE_SEGUNDOS = 30


class ModeloNoDisponible(Exception):
    """No hay un modelo que pueda atender con la configuración actual."""


def recortar(texto: str, largo: int = LARGO_EXTRACTO) -> str:
    """El comienzo del texto, cortado en un espacio: partir «45» en «4» sería una cifra
    que el fragmento no dice, y la regla de fundamentación la bloquearía."""
    if len(texto) <= largo:
        return texto
    corte = texto[: largo + 1].rsplit(" ", 1)[0]
    return corte or texto[:largo]


class ModeloSimulado:
    nombre = "simulado"

    def generar(self, prompt: Prompt) -> str:
        encontrado = re.search(
            r"<contexto_json>\n(.*?)\n</contexto_json>", prompt.usuario, re.DOTALL
        )
        if encontrado is None:
            raise ValueError("El prompt no trae el contexto esperado.")
        partes = []
        for fragmento in json.loads(encontrado[1]):
            extracto = recortar(" ".join(fragmento["texto"].split()))
            partes.append(
                f"{fragmento['norma']}, artículo {fragmento['articulo']}: "
                f"«{extracto}…» [{fragmento['cita']}]"
            )
        return "Respuesta simulada con los fragmentos más cercanos.\n" + "\n".join(partes)


class ModeloRespaldo(ModeloSimulado):
    """Reemplaza al modelo real mientras no está disponible. Ver `docs/respaldos.md`.

    Cumple el mismo contrato que el simulado y se muestra con otro nombre, para que
    `/salud`, las trazas y el registro de ejecución digan que atendió un reemplazo.
    """

    nombre = "respaldo"


class ModeloGemini:
    def __init__(self, nombre: str, clave: str) -> None:
        self.nombre = nombre
        self._clave = clave
        self._cliente = None

    def generar(self, prompt: Prompt) -> str:
        if self._cliente is None:
            # Se importa aquí para que el modo simulado no dependa de este conector.
            from langchain_google_genai import ChatGoogleGenerativeAI

            self._cliente = ChatGoogleGenerativeAI(
                model=self.nombre,
                google_api_key=self._clave,
                max_retries=INTENTOS,
                timeout=LIMITE_SEGUNDOS,
            )
        mensaje = self._cliente.invoke([("system", prompt.sistema), ("human", prompt.usuario)])
        return mensaje.text


_SIMULADO = ModeloSimulado()
_RESPALDO = ModeloRespaldo()
# Los modelos que responden con las normas buscadas por palabras, sin red ni clave.
LOCALES = (ModeloSimulado.nombre, ModeloRespaldo.nombre)
_reales: dict[tuple[str, str], ModeloGemini] = {}


def elegir_modelo() -> Modelo:
    """El modelo que atiende según MODELO. Si no puede atender, falla a la vista."""
    pedido = config.modelo_pedido()
    if pedido == "simulado":
        return _SIMULADO
    if pedido != "real":
        raise ModeloNoDisponible(f"MODELO debe ser uno de {', '.join(config.MODELOS_VALIDOS)}")
    if not config.modelo_configurado():
        # El respaldo nunca entra solo: hace falta pedir el modelo real y permitirlo.
        if config.respaldo_permitido():
            return _RESPALDO
        raise ModeloNoDisponible("falta la variable de entorno GEMINI_API_KEY")
    llave = (config.nombre_modelo_real(), config.clave_modelo())
    if llave not in _reales:
        _reales.clear()
        _reales[llave] = ModeloGemini(*llave)
    return _reales[llave]
