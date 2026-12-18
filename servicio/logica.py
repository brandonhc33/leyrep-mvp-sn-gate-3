"""Une la API con la cadena de respuesta y el registro de estado. No sabe de HTTP."""

import logging
import threading
from time import perf_counter
from typing import Any

from servicio import cadena, conversacion, estado, modelos, seguridad
from servicio.contratos import ContratoIncumplido
from servicio.normas import indice
from servicio.normas.embeddings import EmbeddingsDePalabras, EmbeddingsGemini, espera_por_cuota
from servicio.normas.fragmentos import Fragmento
from servicio.trazas import nueva_traza, registrar_evento


class BuscadorDeNormas:
    """Convierte la pregunta en un vector y busca en el índice de normas activas."""

    def __init__(self, embeddings, indice_abierto: indice.Indice) -> None:
        self._embeddings = embeddings
        self._indice = indice_abierto
        self.umbral_distancia = embeddings.umbral_distancia

    def buscar(self, pregunta: str, k: int) -> list[tuple[Fragmento, float]]:
        return self._indice.buscar(self._embeddings.embed_query(pregunta), k)


# Con el plan gratuito, unas 10 consultas en un minuto agotan la cuota de Gemini. Sin
# traducirlo, la API respondía 500 «error inesperado», como si el servicio hubiera fallado.
CUOTA_AGOTADA = "Gemini rechazó la consulta por cuota agotada; vuelve a intentarlo en un minuto"
# Lo mismo con la demora y la demanda: con `gemini-3.5-flash`, una respuesta que pasa de
# los 30 s de modelos.LIMITE_SEGUNDOS llega como 504 DEADLINE_EXCEEDED, y la API
# respondía 500 (matriz de pruebas con Gemini, 18 de diciembre).
SIN_RESPUESTA_A_TIEMPO = "Gemini no respondió a tiempo; vuelve a intentarlo"
ALTA_DEMANDA = "Gemini tiene alta demanda en este momento; vuelve a intentarlo en unos segundos"


def falla_del_proveedor(error: Exception) -> tuple[str, str] | None:
    """El motivo y el mensaje de una falla de Gemini que no es del servicio; None si es otra.

    Se reconoce por el código que trae el texto del error, que nunca se muestra.
    """
    texto = str(error)
    if espera_por_cuota(error) is not None:
        return "cuota_agotada", CUOTA_AGOTADA
    if "DEADLINE_EXCEEDED" in texto or isinstance(error, TimeoutError) or "Timeout" in type(error).__name__:
        return "sin_respuesta_a_tiempo", SIN_RESPUESTA_A_TIEMPO
    if "503 UNAVAILABLE" in texto:
        return "alta_demanda", ALTA_DEMANDA
    return None

_buscadores: dict[str, BuscadorDeNormas] = {}
_cerrojo = threading.Lock()


def obtener_buscador(nombre_modelo: str) -> BuscadorDeNormas:
    """El buscador se construye la primera vez que se necesita, no al importar."""
    tipo = "palabras" if nombre_modelo in modelos.LOCALES else "gemini"
    with _cerrojo:
        if tipo not in _buscadores:
            embeddings = EmbeddingsDePalabras() if tipo == "palabras" else EmbeddingsGemini()
            _buscadores[tipo] = BuscadorDeNormas(embeddings, indice.asegurar(embeddings))
        return _buscadores[tipo]


def olvidar_buscadores() -> None:
    """Para las pruebas: obliga a abrir el índice de nuevo."""
    with _cerrojo:
        _buscadores.clear()


def responder(pregunta: str) -> dict[str, Any]:
    """Filtra, elige la ruta, responde y devuelve respuesta, fuentes y traza.

    Las rutas, en orden: una orden hostil se rechaza; un saludo o un pedido de ayuda se
    contesta con un texto fijo; un producto sin decreto indexado, con el registro de
    estado; el resto, con las normas.
    """
    inicio = perf_counter()
    with nueva_traza() as traza_id:
        registrar_evento("consulta_recibida", pregunta_len=len(pregunta))
        regla = seguridad.detectar_inyeccion(pregunta)
        if regla is not None:
            # Antes de elegir el modelo: una orden hostil no llega a ninguno.
            registrar_evento(
                "consulta_rechazada",
                motivo=regla,
                ms=round((perf_counter() - inicio) * 1000, 1),
            )
            return {"respuesta": seguridad.RECHAZO, "fuentes": [], "traza_id": traza_id}
        charla = conversacion.detectar(pregunta)
        if charla is not None:
            # Un saludo o un pedido de ayuda no pregunta nada a las normas: ni índice ni modelo.
            resultado = conversacion.responder(charla)
            registrar_evento(
                "respuesta_entregada",
                ruta="conversacion",
                n_fuentes=0,
                respuesta_len=len(resultado["respuesta"]),
                ms=round((perf_counter() - inicio) * 1000, 1),
            )
            return {**resultado, "traza_id": traza_id}
        modelo = modelos.elegir_modelo()
        etapa = "ruta"
        try:
            producto = estado.detectar(pregunta)
            if producto is not None:
                ruta = "registro_estado"
                resultado = estado.responder(producto)
            else:
                ruta = "normas"
                etapa = "indice"
                buscador = obtener_buscador(modelo.nombre)
                etapa = "cadena"
                resultado = cadena.ejecutar(pregunta, modelo, buscador)
        except Exception as error:
            # El mensaje puede repetir la consulta o datos del proveedor: solo el tipo.
            campos = {"etapa": etapa, "tipo_error": type(error).__name__[:80]}
            if isinstance(error, ContratoIncumplido):
                # Qué componente incumplió. El detalle por campo lo escribe el manejador de
                # errores, en una línea que tampoco lleva valores.
                campos["motivo"] = f"contrato_incumplido:{error.componente}"[:80]
            proveedor = falla_del_proveedor(error)
            if proveedor:
                campos["motivo"] = proveedor[0]
            registrar_evento("consulta_con_error", nivel=logging.ERROR, **campos)
            if proveedor:
                # La respuesta o el embedding de la pregunta: los dos llaman a Gemini.
                raise modelos.ModeloNoDisponible(proveedor[1]) from error
            raise
        registrar_evento(
            "respuesta_entregada",
            ruta=ruta,
            n_fuentes=len(resultado["fuentes"]),
            respuesta_len=len(resultado["respuesta"]),
            ms=round((perf_counter() - inicio) * 1000, 1),
        )
        return {**resultado, "traza_id": traza_id}


def estado_producto(id_producto: str) -> dict[str, Any] | None:
    return estado.buscar(id_producto)
