"""Dobles de prueba: un buscador con fragmentos fijos y un modelo que cuenta sus llamadas."""

from servicio.normas.fragmentos import Fragmento


def fragmento(numero: int, norma: str = "Ley 20.920", referencia: str = "Artículo 3") -> Fragmento:
    return Fragmento(
        id=f"prueba-{numero}",
        texto=f"Texto del fragmento {numero}.",
        norma="prueba",
        documento=norma,
        referencia=referencia,
        version="2016-06-01",
        url="https://ejemplo.invalid/norma",
        sha256_pdf="0" * 64,
        id_articulo=f"prueba-articulo-{numero}",
        inicio=0,
    )


def recuperado(numero: int, norma: str = "Ley 20.920", articulo: str = "3") -> dict:
    """Un fragmento como lo entrega `recuperar`, escrito a mano para no depender de él."""
    return {
        "cita": numero,
        "norma": norma,
        "articulo": articulo,
        "enlace": "https://ejemplo.invalid/norma",
        "texto": f"Texto del fragmento {numero}.",
        "id": f"prueba-{numero}",
        "distancia": 0.3,
    }


class BuscadorFijo:
    """Devuelve siempre los mismos fragmentos con las distancias dadas."""

    def __init__(self, encontrados, umbral_distancia=0.8):
        self.encontrados = encontrados
        self.umbral_distancia = umbral_distancia
        self.pedidos = []

    def buscar(self, pregunta, k):
        self.pedidos.append((pregunta, k))
        return self.encontrados[:k]


class ModeloFijo:
    """Responde siempre el mismo texto y cuenta cuántas veces lo llamaron."""

    nombre = "fijo"

    def __init__(self, texto):
        self.texto = texto
        self.llamadas = 0
        self.prompts = []

    def generar(self, prompt):
        self.llamadas += 1
        self.prompts.append(prompt)
        return self.texto
