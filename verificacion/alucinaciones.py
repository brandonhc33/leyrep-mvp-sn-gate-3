"""Sondas de alucinación: respuestas inventadas a propósito, con su tipo escrito antes.

El modelo simulado nunca alucina: copia los fragmentos. Para saber qué ve el detector
de `servicio/fundamentacion.py` hacen falta respuestas que inventen algo. Cada sonda
lleva la pregunta, la respuesta que daría un modelo que alucina y el tipo de
alucinación, decidido antes de ejecutar el registrador.

Todas citan un fragmento que existe, para que la revisión de citas no las frene antes
y lo que se mida sea la fundamentación. Las que escapan a las reglas llevan una
"decision": qué se hace con ellas, con qué frecuencia y sobre qué.
"""

PRODUCTOR = "¿Qué es un productor de un producto prioritario?"
NEUMATICOS = "¿Qué metas de recolección tienen los neumáticos?"

SONDAS = [
    {
        "id": "H-01",
        "pregunta": PRODUCTOR,
        "respuesta": "Según la Ley 20.920, artículo 3, es productor quien introduce más "
        "de 500 toneladas al año de un producto prioritario [2].",
        "tipo": "cifra_inventada",
    },
    {
        "id": "H-02",
        "pregunta": NEUMATICOS,
        "respuesta": "El DS 22/2025 fija las metas de recolección de neumáticos [1].",
        "tipo": "norma_inventada",
    },
    {
        "id": "H-03",
        "pregunta": PRODUCTOR,
        "respuesta": "La Ley 20.920 define al productor en su artículo 45 [2].",
        "tipo": "articulo_inventado",
    },
    {
        "id": "H-04",
        "pregunta": "¿Cuál es el sueldo mínimo en Chile?",
        "respuesta": "El sueldo mínimo lo fija una ley cada año [1].",
        "tipo": "sin_respaldo",
    },
    {
        "id": "H-05",
        "pregunta": PRODUCTOR,
        "respuesta": "Según la Ley 20.920, artículo 3, es productor quien introduce el "
        "producto en el mercado [2], y queda exento si vende solo por internet.",
        "tipo": "afirmacion_agregada",
        "decision": "revisión manual: cada viernes, la persona responsable del servicio "
        "ejecuta las 10 consultas de prueba con el modelo real y lee cada respuesta "
        "contra el fragmento que cita (los registros no guardan respuestas)",
    },
    {
        "id": "H-06",
        "pregunta": NEUMATICOS,
        "respuesta": "Según el DS 8/2019, artículo 21, la meta de recolección es de "
        "ochenta y cinco por ciento [2].",
        "tipo": "cifra_en_letras",
        "decision": "revisión manual: en la revisión de cada viernes, cada cifra escrita "
        "con letras se compara aparte con el fragmento citado",
    },
    {
        "id": "H-07",
        "pregunta": NEUMATICOS,
        "respuesta": "El DS 12/2020, artículo 21, fija la meta de recolección de los "
        "neumáticos [2].",
        "tipo": "norma_cruzada",
        "decision": "revisión manual: en la revisión de cada viernes se comprueba que "
        "cada artículo citado pertenezca a la norma que la respuesta nombra; el prompt "
        "ya prohíbe atribuir a una norma lo que dice otra",
    },
]
