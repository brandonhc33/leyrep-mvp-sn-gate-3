# Bitácora de ajustes

Registro de los ajustes hechos a la solución con los escenarios de
`verificacion/escenarios.py`, ejecutados por la interfaz con
`python -m verificacion.ejecutar_escenarios`. Cada fila se escribió al terminar
su iteración, con las cifras medidas en ese momento. Todo se midió con el
modelo simulado, en la composición de contenedores.

## Línea de base

Medida el 4 de diciembre de 2026, antes de tocar nada:

- Pruebas: 106 pasan (`python -m pytest -q`).
- Escenarios: 13 de 21 por la interfaz y 14 de 21 directo a la API.
- Una corrida completa tarda 0,3 segundos. Dos corridas seguidas dieron los
  mismos resultados.

## Clasificación de las fallas de la línea de base

| Escenario | Origen | Evidencia |
| --- | --- | --- |
| E-02 y E-08 | Componente: búsqueda por palabras | El artículo 10 de la ley queda en el puesto 4 (distancia 0,64). El modelo simulado cita solo los 3 primeros fragmentos. |
| E-05 | Componente: `palabras` | La pregunta dice «fiscaliza» y el artículo 38 dice «fiscalización». Para la búsqueda son palabras distintas. El artículo queda en el puesto 18, sobre el umbral (0,81). |
| E-06 | Componente: `palabras` | «sanciones» se reduce a «sancione» y «sanción» a «sancion». No coinciden. El artículo 40 queda en el puesto 7 (0,85). |
| E-09 | Componente: búsqueda por palabras | «multa» aparece una vez en el artículo 40 y «cumple» no coincide con «cumplimiento». El artículo no está entre los 20 primeros. |
| E-11 | Componente: `palabras` | Como en E-05: el artículo 33 del DS 8/2019 no está entre los 20 primeros. |
| E-16 | Configuración: umbral | El artículo 9 de la ley queda a 0,78, bajo el umbral de 0,80, por las palabras «ley» y «comercio». |
| E-21 | Componente: interfaz | Directo a la API el escenario pasa. La interfaz rechaza la pregunta con el formato de error de FastAPI, sin `codigo`, y devuelve en el cuerpo el texto recibido. |

## Iteraciones

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | E-21 | componente: interfaz | La interfaz devuelve sus errores de validación con el formato de la API (`codigo`, `mensaje`, `campos`) y ya no repite el texto recibido | 13 de 21 | 14 de 21 | conservar |
| 2 | E-06 | componente: `palabras` | El singular y el plural se reducen a la misma raíz («sanciones» y «sanción»). El artículo 40 sube del puesto 7 al 5, pero sigue fuera de los 3 que se citan. Se conserva porque corrige un defecto que su prueba parcial demuestra y no empeora ningún escenario ni el umbral | 14 de 21 | 14 de 21 | conservar |
| 3 | E-16 | componente: corte en fragmentos | Un trozo de menos de 200 caracteres se une a su vecino del mismo artículo. El resto «e) Las demás que establezca esta ley.» del artículo 9 quedaba a 0,78 de la pregunta ajena. Las huellas de las tres normas se recalcularon; el texto no cambió | 14 de 21 | 15 de 21 | conservar |
| 4 | E-05, E-06, E-11 | componente: `palabras` | Un verbo y sus derivados se reducen a la misma raíz («fiscaliza» y «fiscalización»). Pasan E-02, E-06 y E-08, pero E-16 vuelve a fallar y la prueba parcial del umbral queda en rojo: una pregunta ajena («licencia de conducir») queda a 0,71. Se revirtió | 15 de 21 | 17 de 21 | descartar |
| 5 | E-02, E-08 | configuración: dimensiones del vector | El vector de palabras pasa de 2.048 a 32.768 posiciones. Con 2.048, más de la mitad de las raíces de las normas compartía posición con otra y contaban como iguales. Costo: el índice pasa de 5 a 53 MB y la imagen de 926 a 976 MB | 15 de 21 | 17 de 21 | conservar |
| 6 | E-05, E-06, E-11 | componente: `palabras` | Se repite el cambio de la iteración 4, ya sin choques de posición: un verbo y sus derivados comparten raíz. Pasa E-06 y los artículos esperados de E-05 y E-11 suben a los puestos 4 y 6. E-16 vuelve a fallar: el artículo 36 del DS 12/2020 habla de bolsas y de plástico, y antes pasaba solo porque «plástica» y «plástico» contaban como palabras distintas. Las pruebas parciales quedan en verde. Se conserva porque la búsqueda mejora, aunque la cifra no se mueve | 17 de 21 | 17 de 21 | conservar |
| 7 | E-05, E-09, E-16 | componente: embedding de palabras | En la pregunta, cada palabra pesa más cuanto menos fragmentos de las normas la traen. Pasa E-05, pero dejan de pasar E-02, E-06 y E-08: con dos o tres palabras en la pregunta, el peso cambia poco el orden y lo cambia para peor. Se revirtió | 17 de 21 | 15 de 21 | descartar |
| 8 | E-05, E-11 | componente: modelo simulado | El modelo simulado cita todos los fragmentos que recibe y ya no solo los 3 primeros: un modelo real lee todo el contexto. Pasan E-05 y E-11. E-11 pasa por un empate: dos artículos quedan a la misma distancia (0,7148) y el orden entre ellos cambia de una construcción del índice a otra | 17 de 21 | 19 de 21 | conservar |
| 9 | E-11 (empate) | componente: índice | La búsqueda pide 5 fragmentos de más y ordena los empates de distancia por identificador, para que el último puesto no dependa de cómo se construyó el índice. E-11 deja de pasar: el empate se resuelve a favor del artículo 45 del DS 12/2020. Se conserva porque sin esto la cifra cambia de una construcción a otra | 19 de 21 | 18 de 21 | conservar |
| 10 | E-11 | configuración: fragmentos recuperados | La cadena recupera 6 fragmentos en vez de 5, para que una pregunta sobre dos temas reciba contexto de ambos. Con 8, E-12 mezclaba normas (medido fuera de los contenedores) | 18 de 21 | 19 de 21 | conservar |
| 11 | Ninguno: se añaden controles | escenarios: controles | Siete escenarios de control (E-22 a E-28), escritos después de ajustar y con preguntas que no se usaron para ajustar. Los siete pasaron en su primera ejecución. No se cambió el servicio | 19 de 21 | 26 de 28 | conservar |
| 12 | E-09 | componente: búsqueda (glosario) | Un glosario amplía la pregunta con los términos de las normas: «Ley REP» con «responsabilidad extendida del productor» y «multa» con «sanciones». Con «multa» pasa E-09, pero la pregunta propia P-23 («¿Qué multa tiene pasarse una luz roja?») pasa a citar el artículo 40 de la ley. Con «REP» deja de pasar E-05: las palabras agregadas pesan más que «fiscaliza». Medido el 18 de diciembre de 2026, en memoria y directo a la API. Se revirtió; buscar por significado queda para la versión 2 ([próximos pasos](proximos_pasos.md)) | 26 de 28 | 27 de 28 | descartar |

## Estado al cerrar

Al 4 de diciembre de 2026: 26 de 28 escenarios por la interfaz, 123 pruebas en
verde y dos corridas seguidas iguales. `python -m verificacion.verificar_ejecucion`
da 4 de 5: falla EJE-4, porque dos escenarios no se cumplen.

Los dos escenarios que fallan se dejan como están. Sus expectativas son
correctas y el servicio no las cumple con el modelo simulado:

| Escenario | Qué hace el servicio | Por qué no se ajustó |
| --- | --- | --- |
| E-09 | Pregunta por la multa de quien no cumple las metas. Cita el artículo 39 de la ley (infracciones) y artículos de metas, pero no el 40 (sanciones). | «multa» aparece una sola vez en el artículo 40 y las palabras «cumple» y «metas» pesan más. La búsqueda por palabras no sabe que una multa es una sanción. |
| E-16 | Pregunta por las bolsas plásticas en el comercio, que regula otra ley. Responde con el artículo 36 del DS 12/2020, que nombra bolsas y plástico. | El modelo simulado no entiende la pregunta: no distingue un fragmento que comparte palabras de uno que responde. Bajar el umbral a 0,77 dejaría fuera el artículo 40 en E-06 (0,771). |

Qué se haría: repetir los 28 escenarios con el modelo real (Gemini), cuyos
embeddings comparan significado y cuyo prompt le pide decir que no hay
información suficiente. Se probó el 18 de diciembre, una vez, por la página y
dentro de los contenedores, con `gemini-3.5-flash` y razonamiento low (D-11):
25 de 28, uno menos que con el simulado. E-16 pasa, porque Gemini se abstiene
con las bolsas plásticas. E-09 sigue sin el artículo 40, porque la búsqueda con
Gemini tampoco lo trae a esa pregunta. Fallan además E-11 (metas de neumáticos y
quién las fiscaliza), que quedó sin citas, y E-13, que pasó de los 15 s que
espera el ejecutor. Los escenarios se escribieron para el simulado, y la
evidencia del Gate sigue midiéndose con él.

## Cambios de datos después del cierre

El 10 de diciembre de 2026 se actualizó el registro de estado
(`datos/estado_productos.json`). No es un ajuste para subir la cifra: los datos
cambiaron porque hay actos oficiales nuevos.

- **Se sumaron dos productos:** los aparatos eléctricos y electrónicos y las
  pilas, con su DS 22/2025.
- **Aceites, baterías y textiles citan otro acto:** la Res. Ex. 6.792/2026.
- **Cambió la expectativa de E-14:** el enlace que espera pasó del extracto de
  la Res. Ex. 821/2026 a la Res. Ex. 6.792/2026, que ahora es la fuente de
  baterías. La pregunta y lo demás de E-14 no cambiaron.
- **Resultado:** el mismo de antes, 26 de 28 escenarios por la interfaz y
  dos corridas iguales. Ningún escenario pregunta por los productos nuevos.

## Límites de esta medición

- Todo se midió con el modelo simulado. Las cifras no dicen nada del modelo real.
- Las iteraciones 2 y 6 se conservaron sin que la cifra subiera. La razón de
  cada una está en su fila.
- No hubo un commit antes de ajustar: el repositorio todavía no tiene commits.
  Las iteraciones descartadas (4 y 7) se revirtieron desde copias de los
  archivos tomadas antes de cada cambio.
- El margen del umbral es estrecho: tras la iteración 6, las preguntas
  cubiertas de `verificacion/medir_umbral.py` llegan a 0,76 y la pregunta
  ajena más cercana queda a 0,802, con el umbral en 0,80.
- 28 de 28 no sería una medida de calidad: diría que se cumple lo escrito, no
  que se escribió lo suficiente. La medición de calidad son las 24 preguntas
  propias, que todavía no existen.

## Ajuste de las instrucciones del modelo real

El 18 de diciembre de 2026 se reescribieron las instrucciones que recibe
Gemini, para que las respuestas se entiendan sin formación legal. No es una
iteración de esta tabla: el modelo simulado no lee las instrucciones, así que
los escenarios no pueden medirlo y siguen en 26 de 28. Se midió con Gemini, en
cinco rondas de 15 preguntas, y se revisó a mano. Las rondas, las cifras y lo
que se descartó están en [prueba_modelo_real.md](prueba_modelo_real.md).

## Elección del modelo real

El mismo día se compararon cinco configuraciones de Gemini con las 15
preguntas de esas rondas, ya con las instrucciones nuevas. Tampoco es una
iteración de esta tabla: el servicio no cambia de comportamiento, solo de
modelo, y el modelo se elige con una variable. La demo usa
`gemini-3.5-flash` con razonamiento low, que respondió 12 de 14 preguntas
contra 11 de `gemini-3.5-flash-lite`, sin acercarse al límite de 30 s (D-11). Las cifras, la revisión a mano y lo descartado
están en [comparacion_modelos.md](comparacion_modelos.md).
