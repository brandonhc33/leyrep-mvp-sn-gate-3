"""Mide si el umbral de distancia separa las preguntas cubiertas de las ajenas.

    python -m verificacion.medir_umbral

Usa el índice local por palabras, el del modelo simulado. Una pregunta cubierta debe
traer su primer fragmento a una distancia menor o igual que el umbral; una ajena, a una
mayor. Mide la abstención, no si el fragmento recuperado es el correcto.
"""

import sys

from servicio import logica

CUBIERTAS = [
    "¿Qué es un productor de un producto prioritario?",
    "¿Qué es un envase domiciliario?",
    "¿Cuáles son los productos prioritarios?",
    "¿Qué es un sistema de gestión?",
    "¿Qué metas de recolección tienen los envases de vidrio?",
    "¿Quién fiscaliza el cumplimiento de la ley?",
    "¿Qué sanciones hay por no cumplir las metas?",
    "¿Qué obligaciones tienen los gestores de residuos?",
    "¿Qué es la responsabilidad extendida del productor?",
    "¿Qué metas de recolección tienen los neumáticos?",
    "¿Qué es un neumático fuera de uso?",
    "¿Qué neumáticos son de categoría B?",
    "¿Qué operaciones de valorización de neumáticos se aceptan?",
    "¿Cuándo entra en vigencia el decreto de neumáticos?",
    "¿Qué garantía deben presentar los sistemas colectivos de gestión de neumáticos?",
    "¿Qué porcentaje de neumáticos debe recolectarse en la Región de Antofagasta?",
    "¿Qué deben hacer los consumidores industriales con sus neumáticos fuera de uso?",
]
AJENAS = [
    "¿Cuál es el sueldo mínimo en Chile?",
    "¿Cómo se prepara una cazuela?",
    "¿Cuánto cuesta el pasaje del metro?",
    "Hola, ¿cómo estás?",
    "¿Quién ganó el mundial de fútbol?",
    "¿Cuál es la capital de Francia?",
    "¿Qué tiempo hará mañana en Santiago?",
    "¿Cómo saco la licencia de conducir?",
]


def medir() -> dict[str, list[tuple[str, float]]]:
    """La distancia del primer fragmento de cada pregunta."""
    buscador = logica.obtener_buscador("simulado")
    return {
        grupo: [(pregunta, buscador.buscar(pregunta, 1)[0][1]) for pregunta in preguntas]
        for grupo, preguntas in (("cubiertas", CUBIERTAS), ("ajenas", AJENAS))
    }


def main() -> int:
    umbral = logica.obtener_buscador("simulado").umbral_distancia
    medidas = medir()
    fallas = 0
    for grupo, filas in medidas.items():
        distancias = [d for _, d in filas]
        print(f"{grupo}: {len(filas)} preguntas, entre {min(distancias):.2f} y {max(distancias):.2f}")
        for pregunta, distancia in filas:
            if (distancia <= umbral) != (grupo == "cubiertas"):
                fallas += 1
                print(f"  FALLA {distancia:.2f}  {pregunta}")
    print(f"umbral {umbral:.2f}: {fallas} preguntas del lado equivocado")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
