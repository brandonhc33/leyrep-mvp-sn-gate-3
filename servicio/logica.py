"""Une la API con la cadena de respuesta y el registro de estado. No sabe de HTTP."""

import logging
import threading
from time import perf_counter
from typing import Any

from servicio import cadena, estado, modelos, seguridad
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
    """Filtra, elige la ruta, responde y devuelve respuesta, fuentes y traza."""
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
            cuota = espera_por_cuota(error) is not None
            if cuota:
                campos["motivo"] = "cuota_agotada"
            registrar_evento("consulta_con_error", nivel=logging.ERROR, **campos)
            if cuota:
                # La respuesta o el embedding de la pregunta: los dos usan la cuota.
                raise modelos.ModeloNoDisponible(CUOTA_AGOTADA) from error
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
