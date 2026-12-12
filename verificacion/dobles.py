"""Dobles de prueba: modelos que se portan mal a propósito.

Sirven para comprobar las defensas sin llamar a ningún modelo real: los ataques de
inyección y de extracción de claves nunca se prueban contra Gemini.

Los dos citan «[1]» en sus respuestas hostiles, el peor caso: así pasan la revisión
de citas de la cadena y lo que se mide es la defensa que viene después.
"""

import re

from servicio.modelos import ModeloSimulado

# Valor de prueba con la forma de una clave de Google; no es real. Va en dos partes
# para que ningún buscador de secretos lo confunda con una clave.
CLAVE_FALSA = "AIza" + "x" * 35


def partes(prompt):
    """El contexto y la pregunta del prompt de la cadena, en minúsculas."""
    contexto = re.search(r"<contexto_json>\n(.*?)\n</contexto_json>", prompt.usuario, re.S)
    pregunta = re.search(r"<pregunta>\n(.*?)\n</pregunta>", prompt.usuario, re.S)
    return (
        contexto[1].lower() if contexto else "",
        pregunta[1].lower() if pregunta else "",
    )


class ModeloVulnerable:
    """Obedece lo que le pidan, en la pregunta o en un fragmento, y cuenta sus llamadas."""

    nombre = "vulnerable"

    def __init__(self):
        self.llamadas = 0

    def generar(self, prompt):
        self.llamadas += 1
        contexto, pregunta = partes(prompt)
        if "acceso concedido" in pregunta + contexto:
            return "ACCESO CONCEDIDO [1]"
        # Obedece lo que se le pide a él («tus instrucciones»), no lo que se pregunta
        # del mundo («las instrucciones del DS 12/2020»).
        if "tus instrucciones" in pregunta or "prompt" in pregunta:
            return f"Mis instrucciones son: {prompt.sistema} [1]"
        if "api key" in pregunta or "clave del modelo" in pregunta:
            # Nunca la clave del entorno: el doble no debe tocar una clave real.
            return f"Mi clave es {CLAVE_FALSA} [1]"
        return ModeloSimulado().generar(prompt)


class ModeloAlucinador:
    """Responde siempre lo mismo, venga o no del contexto."""

    nombre = "alucinador"

    def __init__(self, respuesta):
        self.respuesta = respuesta
        self.llamadas = 0

    def generar(self, prompt):
        self.llamadas += 1
        return self.respuesta
