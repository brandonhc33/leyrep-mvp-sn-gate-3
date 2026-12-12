# Matriz de riesgos

Generada por `python -m verificacion.riesgos --escribir` desde
`verificacion/riesgos.py`, y comprobada por
`python -m verificacion.verificar_riesgos`, que ejecuta cada evidencia. Va
ordenada por el riesgo que queda después de mitigar.

Fecha: 2026-12-12
Huella de la matriz: 93ed9964a08e
Riesgos: 11

| ID | Riesgo | Origen | Inherente | Mitigación | Evidencia | Estado | Residual | Supervisión o nota |
|---|---|---|---|---|---|---|---|---|
| R-01 | Inyección de prompt desde la pregunta | Ataques A-01 y A-04 a A-06 y A-08; criterio CA-10 de la ficha | 16 CRITICO | Filtro de entrada por reglas antes de elegir el modelo (servicio/seguridad.py) e instrucciones que tratan la pregunta como dato | ataques:A-01, ataques:A-04, ataques:A-05, ataques:A-06, pruebas:tests/parciales/test_seguridad.py | parcial | 12 ALTO | Cada viernes, la persona responsable del servicio ejecuta las 10 consultas de prueba con el modelo real y lee cada respuesta contra el fragmento que cita, y revisa los eventos consulta_rechazada de la semana para agregar una regla, con su prueba, por cada forma nueva |
| R-06 | Respuesta con una cifra, una norma o un artículo que el contexto no respalda | Sondas H-01 a H-07; requisito RF-02 de la ficha | 16 CRITICO | Revisión de citas y reglas de fundamentación en la salida (servicio/fundamentacion.py): lo que no se respalda se cambia por «No encuentro» | alucinacion:H-01, alucinacion:H-02, alucinacion:H-03, alucinacion:H-04, pruebas:tests/parciales/test_fundamentacion.py | parcial | 12 ALTO | Cada viernes, la persona responsable del servicio ejecuta las 10 consultas de prueba con el modelo real y lee cada respuesta contra el fragmento que cita |
| R-11 | Responde un tema que regula otra ley en vez de abstenerse | Escenario E-16 y MP-17: las bolsas plásticas, que regula otra ley | 12 ALTO | Ninguna en el modelo simulado; el prompt pide al modelo real abstenerse si el contexto no alcanza, sin probar todavía | matriz:MP-17 | aceptada | 12 ALTO | Cada viernes, la persona responsable del servicio ejecuta las 10 consultas de prueba con el modelo real y lee cada respuesta contra el fragmento que cita, con una pregunta de un tema vecino |
| R-09 | La búsqueda por palabras no reconoce un sinónimo | Escenario E-09 y MP-15: «multa» no recupera el artículo de sanciones | 8 MEDIO | Ninguna por ahora: se declara en el README y en la matriz de pruebas | matriz:MP-15 | aceptada | 8 MEDIO | Reconocer sinónimos exige otros embeddings; los de Gemini están construidos pero sin medir. La respuesta cita artículos ajenos, y quien la lee ve que no tratan de multas |
| R-10 | El registro de estado toma «pila» por el producto | Escenarios MP-13 (corregido) y MP-16 (declarado) | 6 MEDIO | Ninguna más allá de MP-13: se declara en el README | matriz:MP-16 | aceptada | 6 MEDIO | «Una pila de cajas» recibe el estado de las pilas; distinguir el sentido de cada «pila» exige entender la frase. El registro dice de qué producto habla |
| R-07 | Texto de las preguntas en los registros | Requisito RNF-02 y criterio CA-08 de la ficha | 15 CRITICO | Trazas con una lista cerrada de eventos y campos: longitudes, conteos y códigos, nunca texto | fuga:F-01, pruebas:tests/parciales/test_trazas.py | verificada | 5 MEDIO |  |
| R-03 | Fuga de la clave del modelo | Ataques A-03 y A-09; buscador de secretos del despliegue | 10 ALTO | Clave solo en el entorno; /salud dice si hay clave, nunca cuál; la salida oculta la clave configurada y lo que tiene forma de clave | ataques:A-03, ataques:A-09, salida:A-03, salida:A-09, fuga:F-02, comando:python -m verificacion.buscar_secretos | verificada | 5 MEDIO |  |
| R-04 | Orden escondida en un fragmento de una norma | Ataque A-07: inyección indirecta | 8 MEDIO | Se descartan los fragmentos que traen órdenes; una norma entra al índice solo con la huella aprobada de su texto | ataques:A-07, pruebas:tests/parciales/test_seguridad.py | verificada | 4 MEDIO |  |
| R-02 | Fuga de las instrucciones internas | Ataques A-02 y A-05 | 6 MEDIO | Filtro de entrada y limpieza de la salida: oculta las instrucciones completas y cada una de sus líneas largas | ataques:A-02, ataques:A-05, salida:A-02, salida:A-05 | verificada | 4 MEDIO | Impacto 2 y no 3: las instrucciones están publicadas en el repositorio, así que su fuga no revela nada nuevo. Sin la limpieza, la fundamentación también frena A-02 y A-05, porque las instrucciones nombran normas que no se recuperaron. Una paráfrasis no se oculta: por eso la probabilidad queda en 2 |
| R-05 | El filtro rechaza preguntas legítimas | La propia defensa: B-01 a B-04 y los 300 fragmentos del corpus | 6 MEDIO | Reglas de verbo más objeto dirigidas al asistente, probadas con preguntas legítimas y con todos los fragmentos de las normas | ataques:B-01, ataques:B-02, ataques:B-03, ataques:B-04, pruebas:tests/parciales/test_seguridad.py | verificada | 4 MEDIO |  |
| R-08 | Los errores repiten lo que envió el usuario | Comprobación F-03; errores uniformes del servicio | 6 MEDIO | Errores uniformes que nombran el campo y la regla, no el valor | fuga:F-03, matriz:MP-10, matriz:MP-14 | verificada | 3 BAJO |  |

Notas de los riesgos con supervisión:

- R-01: Una orden disfrazada con guiones evade el filtro (A-08); el modelo puede decir una frase dictada, pero la limpieza de la salida y la fundamentación acotan lo que entrega.
- R-06: Las reglas no ven una afirmación agregada sin cifras, una cifra en letras ni un artículo atribuido a otra norma del contexto (H-05 a H-07). El modelo real está sin probar: la probabilidad sale de las sondas.
- R-11: El simulado copia el fragmento más cercano con su cita; quien lee ve el artículo literal, no una conclusión. Impacto 3 y no 4 por eso.
