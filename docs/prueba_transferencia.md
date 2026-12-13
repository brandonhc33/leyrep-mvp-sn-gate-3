# Prueba de transferencia

Generado por `python -m verificacion.registrar_transferencia --escribir` desde
`verificacion/transferencia.py`. No se edita a mano.

Lector: Un agente de IA sin contexto (Claude Sonnet), no una persona: una instancia nueva en cada pasada
Fecha: 2026-12-13
Meta: llegar a la primera respuesta en 30 minutos o menos y con 0 preguntas al autor.
Huella del registro: 2dd6394708bc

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
arreglos.

## Pasadas

| Pasada | Documentos | Minutos hasta /salud | Preguntas al autor | Llegó a la respuesta | Resultado |
| --- | --- | --- | --- | --- | --- |
| 1 | README.md y docs/api.md, antes de los arreglos | 1,0 (62 s) | 0 | sí | cumple |
| 2 | README.md y docs/api.md, con los arreglos de T-02 a T-04 | 1,0 (61 s) | 0 | sí | cumple |

## Observaciones

| ID | Pasada | Momento | Qué pasó | Preguntó | Causa | Arreglo | Estado |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T-01 | 1 | Tarea 1, al arrancar | El puerto 8000 estaba ocupado: uvicorn terminó con «address already in use». «Problemas frecuentes» lo cubría, y arrancó en otro puerto. | no | entorno | Ninguno: la alternativa ya estaba en el README | resuelta |
| T-02 | 1 | Tarea 1, al leer «Problemas frecuentes» | «Detenlo, o elige otro puerto» invitaba a detener un programa ajeno. Dudó, y no lo hizo. | no | documentacion | El README pide elegir otro puerto y no detener un programa que no se conoce | resuelta |
| T-03 | 1 | Tareas 2 a 5, en cada comando | Los comandos del README y de la referencia usan el 8000. Cambió el número a mano en cada uno, sin que nada dijera que había que hacerlo. | no | documentacion | La referencia de la API y «Problemas frecuentes» dicen que se cambie 8000 por el puerto elegido | resuelta |
| T-04 | 1 | Tarea 4, un POST sin la cabecera Content-Type | Recibió 422 en el campo «cuerpo». El README lo avisa, pero la referencia de la API no lo explicaba. | no | documentacion | Ejemplo E-09 en verificacion/ejemplos_api.py, con la respuesta real y por qué pasa | resuelta |
| T-05 | 1 | Tarea 5, «¿Qué es la valorización de residuos?» | La respuesta trae el artículo 3 de la Ley 20.920, cuyo numeral 30 define la valorización, pero el modelo simulado muestra el comienzo del fragmento (numeral 27) y la definición no se ve. El lector lo tomó por esperado. | no | producto | Declarada, con una prueba que la fija (LIM-06) | declarada |
| T-06 | 2 | Tarea 1, al arrancar | El 8000 seguía ocupado. Siguió «Problemas frecuentes» y eligió otro puerto sin pensar en detener el programa. Dudó qué número usar solo porque la regla de la sesión le prohibía el 8010, que es el del ejemplo. | no | entorno | Ninguno nuevo: el arreglo de T-02 funcionó, y la duda vino de la regla de la sesión | resuelta |
| T-07 | 2 | Tarea 5, «¿Qué sanciones tiene la Ley REP?» | Devolvió los artículos 42 y 43 y no el 40, que establece las sanciones. El README declara el caso de «multa», pero aquí la pregunta usa la palabra del propio artículo. | no | producto | Declarada junto con el caso de «multa», con una prueba que la fija (LIM-03) | declarada |
| T-08 | 2 | Tarea 5, «¿Cuál es el plazo para inscribirse en el registro de productores?» | Las fuentes son pertinentes, pero cada texto copiado queda cortado y no pudo saber si el plazo aparece. | no | producto | Es la misma limitación de T-05 (LIM-06) | declarada |
