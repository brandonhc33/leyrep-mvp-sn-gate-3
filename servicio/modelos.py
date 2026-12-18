"""Modelos que redactan la respuesta: uno simulado, por omisión, Gemini y su respaldo.

El simulado no entiende la pregunta: copia el comienzo de cada fragmento que recibe,
hasta el final de una oración, y lo cita. Sirve para probar y demostrar toda la cadena
sin clave, red ni costo.
"""

import json
import re

from servicio import config
from servicio.cadena import Modelo, Prompt

LARGO_EXTRACTO = 200
# Hasta cuánto se alarga un extracto para no cortar una oración: «los productores de…»
# no se lee como una respuesta.
LARGO_ORACION = 420
# Un punto o un punto y coma seguido de mayúscula o de un literal («b)», «21)»). Así no
# se corta en «20.920» ni en «art. 5», y una definición no queda en «Producto prioritario:».
FIN_DE_ORACION = re.compile(r"[.;](?=\s+(?:[«(A-ZÁÉÍÓÚÑ]|[0-9a-z]{1,3}\)))|[.;]$")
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


def hasta_fin_de_oracion(texto: str, largo: int = LARGO_ORACION) -> tuple[str, bool]:
    """El comienzo del texto hasta el último fin de oración que cabe, y si quedó completo.

    Un encabezado como «Artículo 9º.- Responsabilidad extendida del productor.» no
    basta: se sigue hasta una oración de LARGO_EXTRACTO caracteres o más. Si ninguna
    termina antes de `largo`, se corta como antes, en un espacio.
    """
    if len(texto) <= largo:
        return texto, True
    finales = [m.end() for m in FIN_DE_ORACION.finditer(texto[: largo + 1]) if m.end() >= LARGO_EXTRACTO // 2]
    if finales:
        return texto[: finales[-1]], False
    return recortar(texto), False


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
            extracto, completo = hasta_fin_de_oracion(" ".join(fragmento["texto"].split()))
            # Los puntos suspensivos avisan que el artículo sigue.
            sigue = "" if completo else " …" if extracto.endswith((".", ";")) else "…"
            partes.append(
                f"{fragmento['norma']}, artículo {fragmento['articulo']}: "
                f"«{extracto}{sigue}» [{fragmento['cita']}]"
            )
        return "Respuesta simulada con los fragmentos más cercanos.\n" + "\n".join(partes)


class ModeloRespaldo(ModeloSimulado):
    """Reemplaza al modelo real mientras no está disponible. Ver `docs/respaldos.md`.

    Cumple el mismo contrato que el simulado y se muestra con otro nombre, para que
    `/salud`, las trazas y el registro de ejecución digan que atendió un reemplazo.
    """

    nombre = "respaldo"


class ModeloGemini:
    def __init__(self, nombre: str, clave: str, razonamiento: str = "") -> None:
        self.nombre = nombre
        self._clave = clave
        self.razonamiento = razonamiento
        self._cliente = None

    def generar(self, prompt: Prompt) -> str:
        if self._cliente is None:
            # Se importa aquí para que el modo simulado no dependa de este conector.
            from langchain_google_genai import ChatGoogleGenerativeAI

            # Sin nivel pedido, el conector no lo envía y cada modelo usa el suyo.
            nivel = {"reasoning_effort": self.razonamiento} if self.razonamiento else {}
            self._cliente = ChatGoogleGenerativeAI(
                model=self.nombre,
                google_api_key=self._clave,
                max_retries=INTENTOS,
                timeout=LIMITE_SEGUNDOS,
                **nivel,
            )
        mensaje = self._cliente.invoke([("system", prompt.sistema), ("human", prompt.usuario)])
        return mensaje.text


_SIMULADO = ModeloSimulado()
_RESPALDO = ModeloRespaldo()
# Los modelos que responden con las normas buscadas por palabras, sin red ni clave.
LOCALES = (ModeloSimulado.nombre, ModeloRespaldo.nombre)
_reales: dict[tuple[str, str, str], ModeloGemini] = {}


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
    razonamiento = config.razonamiento_modelo_real()
    if razonamiento and razonamiento not in config.NIVELES_DE_RAZONAMIENTO:
        raise ModeloNoDisponible(
            f"RAZONAMIENTO_GEMINI debe quedar vacía o ser uno de "
            f"{', '.join(config.NIVELES_DE_RAZONAMIENTO)}"
        )
    llave = (config.nombre_modelo_real(), config.clave_modelo(), razonamiento)
    if llave not in _reales:
        _reales.clear()
        _reales[llave] = ModeloGemini(*llave)
    return _reales[llave]
