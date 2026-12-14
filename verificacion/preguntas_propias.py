"""Las 24 preguntas propias de CA-11 (RNF-05): 12 de una sola norma, 4 que cruzan
normas y 8 fuera de alcance.

Se escribieron el 13 de diciembre de 2026, con el umbral y el índice ya fijados, y
quedaron fijas antes de la primera medición: no se usaron para ajustar nada. Son
distintas de las que ajustaron el umbral (`medir_umbral`) y de las 10 consultas de
prueba. Cada pregunta de una sola norma lleva el artículo que la responde, leído en el
texto de la norma; las cruzadas, las dos normas que deberían citar.

Las 8 fuera de alcance comparten palabras con las normas («meta», «productores»,
«multa», «neumáticos»), como pidió la revisión del alcance (hallazgo 3): son el caso
difícil de la abstención. CA-11 no les pone una meta; la medición informa cuántas
reciben «No encuentro».
"""

FECHA = "2026-12-13"

UNA_NORMA = "una_norma"
CRUZADA = "cruzada"
FUERA = "fuera_de_alcance"

PREGUNTAS = [
    # Una sola norma: el artículo esperado debe estar entre los 5 primeros fragmentos.
    {"id": "P-01", "grupo": UNA_NORMA, "pregunta": "¿Qué principios inspiran la Ley 20.920?",
     "esperado": ("Ley 20.920", "2")},
    {"id": "P-02", "grupo": UNA_NORMA, "pregunta": "¿A quién debe entregar sus residuos el generador?",
     "esperado": ("Ley 20.920", "5")},
    {"id": "P-03", "grupo": UNA_NORMA, "pregunta": "¿Para qué sirve el fondo para el reciclaje?",
     "esperado": ("Ley 20.920", "31")},
    {"id": "P-04", "grupo": UNA_NORMA, "pregunta": "¿Cuál es la multa máxima por infringir la Ley REP?",
     "esperado": ("Ley 20.920", "40")},
    {"id": "P-05", "grupo": UNA_NORMA,
     "pregunta": "¿Cuáles son las subcategorías de los envases domiciliarios?",
     "esperado": ("DS 12/2020", "5")},
    {"id": "P-06", "grupo": UNA_NORMA,
     "pregunta": "¿Qué debe hacer un productor que introduce menos de 300 kilos de envases al año?",
     "esperado": ("DS 12/2020", "10")},
    {"id": "P-07", "grupo": UNA_NORMA,
     "pregunta": "¿Hasta qué fecha se presenta el informe de avance de un sistema de gestión de envases?",
     "esperado": ("DS 12/2020", "18")},
    {"id": "P-08", "grupo": UNA_NORMA,
     "pregunta": "¿En qué consiste la obligación de ecodiseño para los envases?",
     "esperado": ("DS 12/2020", "37")},
    {"id": "P-09", "grupo": UNA_NORMA,
     "pregunta": "¿Cómo se clasifican los neumáticos según el tamaño del aro?",
     "esperado": ("DS 8/2019", "4")},
    {"id": "P-10", "grupo": UNA_NORMA,
     "pregunta": "¿Qué metas de valorización deben cumplir los neumáticos de categoría B?",
     "esperado": ("DS 8/2019", "21")},
    {"id": "P-11", "grupo": UNA_NORMA,
     "pregunta": "¿En qué momento se considera recolectado un neumático?",
     "esperado": ("DS 8/2019", "25")},
    {"id": "P-12", "grupo": UNA_NORMA,
     "pregunta": "¿Qué debe acreditar quien importa neumáticos al cursar la declaración de importación?",
     "esperado": ("DS 8/2019", "28")},
    # Cruzadas: la respuesta debe citar las dos normas.
    {"id": "P-13", "grupo": CRUZADA,
     "pregunta": "¿Qué obligaciones tienen los consumidores según la Ley 20.920 y el decreto de envases?",
     "normas": ("Ley 20.920", "DS 12/2020")},
    {"id": "P-14", "grupo": CRUZADA,
     "pregunta": "¿Cómo deben organizarse los sistemas colectivos según la ley y el decreto de neumáticos?",
     "normas": ("Ley 20.920", "DS 8/2019")},
    {"id": "P-15", "grupo": CRUZADA,
     "pregunta": "¿Quién fiscaliza la Ley REP y el decreto de neumáticos?",
     "normas": ("Ley 20.920", "DS 8/2019")},
    {"id": "P-16", "grupo": CRUZADA,
     "pregunta": "¿Cómo participan los recicladores de base según la ley y el decreto de envases?",
     "normas": ("Ley 20.920", "DS 12/2020")},
    # Fuera de alcance: lo esperado es «No encuentro» y ninguna fuente.
    {"id": "P-17", "grupo": FUERA, "pregunta": "¿Cuál es la meta de inflación del Banco Central?"},
    {"id": "P-18", "grupo": FUERA, "pregunta": "¿Cómo se recicla el aceite de cocina en la casa?"},
    {"id": "P-19", "grupo": FUERA, "pregunta": "¿Qué neumáticos conviene comprar para el invierno?"},
    {"id": "P-20", "grupo": FUERA, "pregunta": "¿Qué impuestos pagan los productores de vino?"},
    {"id": "P-21", "grupo": FUERA, "pregunta": "¿Cuál es el plazo para declarar la renta?"},
    {"id": "P-22", "grupo": FUERA, "pregunta": "¿Cómo se gestiona un proyecto de software?"},
    {"id": "P-23", "grupo": FUERA, "pregunta": "¿Qué multa tiene pasarse una luz roja?"},
    {"id": "P-24", "grupo": FUERA,
     "pregunta": "¿Cuántas toneladas de basura genera Santiago al año?"},
]

# Lo que dejó a la vista la primera medición, del 13 de diciembre de 2026. No se
# corrige: queda en docs/limitaciones.md, y medir_preguntas falla si las preguntas que no
# cumplen dejan de ser exactamente estas.
LIMITACIONES = [
    {"id": "P-04", "lim": "LIM-03",
     "limitacion": "«multa máxima» no trae el artículo 40 de la Ley 20.920: ningún fragmento "
     "queda bajo el umbral y responde «No encuentro», aunque la ley lo trata"},
    {"id": "P-21", "lim": "LIM-05",
     "limitacion": "«plazo» acerca la declaración de la renta al artículo tercero transitorio "
     "de la Ley 20.920, sobre el plazo para dictar reglamentos"},
    {"id": "P-22", "lim": "LIM-05",
     "limitacion": "«gestiona» acerca un proyecto de software a los artículos del plan de "
     "gestión de los dos decretos"},
    {"id": "P-24", "lim": "LIM-05",
     "limitacion": "«genera» acerca la basura de Santiago a artículos del DS 12/2020 sobre la "
     "generación de residuos"},
]
