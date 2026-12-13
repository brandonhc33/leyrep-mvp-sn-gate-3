"""Prueba de transferencia: alguien sin contexto pone el servicio en marcha con la documentación.

Los datos de las dos pasadas. `python -m verificacion.registrar_transferencia --escribir`
los lleva a docs/prueba_transferencia.md, y `python -m verificacion.verificar_transferencia`
los comprueba.

Cada observación tiene una causa, que decide qué se hace con ella:
- documentacion: falta algo en el documento o dice algo equivocado; se corrige y
  "verificacion" dice dónde está el cambio (archivo y frase).
- entorno: depende del equipo de quien prueba y era previsible; el documento trae la
  alternativa ("verificacion" dice dónde).
- expectativa: esperaba algo que el proyecto no promete; el documento aclara lo que sí.
- producto: el servicio no hace lo que una persona razonable esperaría; se declara
  como limitación ("ref" la nombra, en docs/limitaciones.md).

Adaptado de la actividad del bloque 45.
"""

LECTOR = (
    "Un agente de IA sin contexto (Claude Sonnet), no una persona: una instancia nueva "
    "en cada pasada"
)
FECHA = "2026-12-13"
META = {"minutos": 30, "preguntas": 0}
CAUSAS = ("documentacion", "entorno", "expectativa", "producto")
ESTADOS = ("resuelta", "declarada")

COMO_SE_HIZO = """\
El proyecto no tiene compañero de equipo, así que la prueba la hizo un agente de IA
al que no se le dio ningún contexto. En cada pasada clonó el repositorio y solo
podía leer `README.md` y `docs/api.md`. Lo que no pudiera resolver con ellos
contaba como pregunta al autor. Tenía cinco tareas: arrancar el servicio sin
Docker hasta que `/salud` diera «ok», preguntar qué es un productor, consultar el
estado de un producto, provocar un error y entenderlo, y hacer dos preguntas
propias.

Los tiempos son del agente, medidos con `date +%s` desde que clonó hasta que
`/salud` respondió. Una persona lee más despacio, así que no son comparables. Lo
que sí vale son las observaciones: dónde dudó, qué hizo y qué tuvo que suponer.
La causa de cada una la decidió el autor, no el agente.

El puerto 8000 estaba ocupado por otro programa del autor. El agente tenía
prohibido detener procesos que no arrancó y usar claves.

La primera pasada ya cumplió la meta, porque el diario de fricción del bloque 44
había corregido el README. Aun así dejó tres arreglos de documentación y una
limitación. La segunda pasada, con otra instancia, partió del commit con esos
arreglos."""

PASADAS = [
    {
        "numero": 1,
        "documentos": "README.md y docs/api.md, antes de los arreglos",
        "segundos": 62,
        "preguntas_al_autor": 0,
        "llego_a_respuesta": True,
    },
    {
        "numero": 2,
        "documentos": "README.md y docs/api.md, con los arreglos de T-02 a T-04",
        "segundos": 61,
        "preguntas_al_autor": 0,
        "llego_a_respuesta": True,
    },
]

OBSERVACIONES = [
    {
        "id": "T-01",
        "pasada": 1,
        "momento": "Tarea 1, al arrancar",
        "que_paso": "El puerto 8000 estaba ocupado: uvicorn terminó con «address already "
        "in use». «Problemas frecuentes» lo cubría, y arrancó en otro puerto.",
        "pregunto": False,
        "causa": "entorno",
        "arreglo": "Ninguno: la alternativa ya estaba en el README",
        "verificacion": ("README.md", "address already in use"),
        "estado": "resuelta",
    },
    {
        "id": "T-02",
        "pasada": 1,
        "momento": "Tarea 1, al leer «Problemas frecuentes»",
        "que_paso": "«Detenlo, o elige otro puerto» invitaba a detener un programa ajeno. "
        "Dudó, y no lo hizo.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "El README pide elegir otro puerto y no detener un programa que no se "
        "conoce",
        "verificacion": ("README.md", "no detengas un programa que no sabes qué hace"),
        "estado": "resuelta",
    },
    {
        "id": "T-03",
        "pasada": 1,
        "momento": "Tareas 2 a 5, en cada comando",
        "que_paso": "Los comandos del README y de la referencia usan el 8000. Cambió el "
        "número a mano en cada uno, sin que nada dijera que había que hacerlo.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "La referencia de la API y «Problemas frecuentes» dicen que se cambie "
        "8000 por el puerto elegido",
        "verificacion": ("docs/api.md", "cambia 8000 por ese número"),
        "estado": "resuelta",
    },
    {
        "id": "T-04",
        "pasada": 1,
        "momento": "Tarea 4, un POST sin la cabecera Content-Type",
        "que_paso": "Recibió 422 en el campo «cuerpo». El README lo avisa, pero la "
        "referencia de la API no lo explicaba.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Ejemplo E-09 en verificacion/ejemplos_api.py, con la respuesta real y "
        "por qué pasa",
        "verificacion": ("docs/api.md", "Sin la cabecera Content-Type"),
        "estado": "resuelta",
    },
    {
        "id": "T-05",
        "pasada": 1,
        "momento": "Tarea 5, «¿Qué es la valorización de residuos?»",
        "que_paso": "La respuesta trae el artículo 3 de la Ley 20.920, cuyo numeral 30 "
        "define la valorización, pero el modelo simulado muestra el comienzo del "
        "fragmento (numeral 27) y la definición no se ve. El lector lo tomó por esperado.",
        "pregunto": False,
        "causa": "producto",
        "arreglo": "Declarada, con una prueba que la fija",
        "ref": "LIM-06",
        "estado": "declarada",
    },
    {
        "id": "T-06",
        "pasada": 2,
        "momento": "Tarea 1, al arrancar",
        "que_paso": "El 8000 seguía ocupado. Siguió «Problemas frecuentes» y eligió otro "
        "puerto sin pensar en detener el programa. Dudó qué número usar solo porque la "
        "regla de la sesión le prohibía el 8010, que es el del ejemplo.",
        "pregunto": False,
        "causa": "entorno",
        "arreglo": "Ninguno nuevo: el arreglo de T-02 funcionó, y la duda vino de la "
        "regla de la sesión",
        "verificacion": ("README.md", "no detengas un programa que no sabes qué hace"),
        "estado": "resuelta",
    },
    {
        "id": "T-07",
        "pasada": 2,
        "momento": "Tarea 5, «¿Qué sanciones tiene la Ley REP?»",
        "que_paso": "Devolvió los artículos 42 y 43 y no el 40, que establece las "
        "sanciones. El README declara el caso de «multa», pero aquí la pregunta usa la "
        "palabra del propio artículo.",
        "pregunto": False,
        "causa": "producto",
        "arreglo": "Declarada junto con el caso de «multa», con una prueba que la fija",
        "ref": "LIM-03",
        "estado": "declarada",
    },
    {
        "id": "T-08",
        "pasada": 2,
        "momento": "Tarea 5, «¿Cuál es el plazo para inscribirse en el registro de "
        "productores?»",
        "que_paso": "Las fuentes son pertinentes, pero cada texto copiado queda cortado y "
        "no pudo saber si el plazo aparece.",
        "pregunto": False,
        "causa": "producto",
        "arreglo": "Es la misma limitación de T-05",
        "ref": "LIM-06",
        "estado": "declarada",
    },
]
