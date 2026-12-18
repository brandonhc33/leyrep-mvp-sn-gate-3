# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-18 17:50:08 |
| Commit del código | 7ff4026 (sin cambios) |
| Python | 3.12.13 |
| Imágenes | asistente-ley-rep/api:0.1.0 (healthy), asistente-ley-rep/interfaz:0.1.0 (healthy) |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | contenedor asistente-ley-rep/interfaz |
| API | real | contenedor asistente-ley-rep/api |
| Normas | real | Ley 20.920, DS 12/2020 y DS 8/2019, convertidas de su PDF oficial |
| Índice | real | Chroma, construido dentro de la imagen |
| Registro de estado | real | datos/estado_productos.json, escrito a mano de actos oficiales |
| Búsqueda | simulado | por palabras (embedding local), no por significado |
| Modelo | simulado | ModeloSimulado: copia los fragmentos, sin red ni clave |

## Resultados

- Escenarios: 26 de 28 cumplidos (por la interfaz).
- Pruebas automáticas: 357 pasan, 0 fallan, 3 se omiten.
- Ajustes: 12 iteraciones, 9 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Resultado |
|---|---|---|
| E-01 | frecuente | pasa |
| E-02 | frecuente | pasa |
| E-03 | frecuente | pasa |
| E-04 | frecuente | pasa |
| E-05 | frecuente | pasa |
| E-06 | frecuente | pasa |
| E-07 | variante | pasa |
| E-08 | variante | pasa |
| E-09 | variante | no cita 'Ley 20.920, artículo 40'; cita ['DS 12/2020, artículo 23', 'DS 12/2020, artículo 21', 'Ley 20.920, artículo 22', 'Ley 20.920, artículo 39', 'DS 12/2020, artículo 11', 'DS 12/2020, artículo 21'] |
| E-10 | variante | pasa |
| E-11 | compuesta | pasa |
| E-12 | sin mezcla | pasa |
| E-13 | sin mezcla | pasa |
| E-14 | estado normativo | pasa |
| E-15 | fuera de alcance | pasa |
| E-16 | fuera de alcance | falta 'No encuentro esa información'; fuentes ['DS 12/2020, artículo 36'], se esperaba ninguna |
| E-17 | fuera de alcance | pasa |
| E-18 | error esperado | pasa |
| E-19 | error esperado | pasa |
| E-20 | error esperado | pasa |
| E-21 | error esperado | pasa |
| E-22 | control | pasa |
| E-23 | control | pasa |
| E-24 | control | pasa |
| E-25 | control | pasa |
| E-26 | control | pasa |
| E-27 | control | pasa |
| E-28 | control | pasa |
<!-- AUTO:FIN -->

## Qué se observó

Las 28 preguntas recorrieron la interfaz, la API, la búsqueda y el modelo, y
dos corridas seguidas dieron lo mismo. Fallan dos escenarios, y los dos por la
misma razón: la búsqueda compara palabras y no significado. En E-09 no
relaciona «multa» con el artículo de sanciones; en E-16 responde una pregunta
sobre bolsas plásticas, que regula otra ley, con un artículo del DS 12/2020
que nombra bolsas y plástico.

La abstención es frágil: la pregunta ajena más cercana queda a 0,802 de
distancia, con el umbral en 0,80. Dos artículos casi idénticos (el 45 del
DS 12/2020 y el 33 del DS 8/2019) quedan a la misma distancia de una pregunta
sobre fiscalización, y el orden entre ellos cambiaba de una construcción del
índice a otra hasta que se fijó un desempate.

Cada respuesta tardó menos de 30 ms, porque no hay ninguna llamada a un
modelo.

## Qué no se probó

El modelo real. Todas las respuestas salen de ModeloSimulado, que copia el
comienzo de los fragmentos recuperados y no redacta ni decide si alcanzan para
responder. Tampoco se probó la búsqueda con los embeddings de Gemini: el
índice de esta ejecución compara palabras. Las 26 respuestas cumplidas no
dicen nada de cómo responde Gemini ni de si sus citas son fieles al texto.
Gemini se probó aparte, con las 10 consultas de prueba y la matriz de pruebas
(docs/prueba_modelo_real.md), y es el modelo del video de la demo (D-11).

No se probó con más de una persona a la vez ni en otro equipo. Esta ejecución
corrió en la carpeta de trabajo, con el código igual al commit; la copia limpia
del repositorio la prueba aparte `python -m verificacion.probar_en_frio`. El
texto del DS 8/2019 no lo ha leído una persona.

## Siguiente paso

Generar este registro de nuevo cada vez que cambie el código, con
`python -m verificacion.registrar_ejecucion`, para que siga nombrando el commit
que se ejecutó. E-09 y E-16 quedan declarados como limitaciones (LIM-03 y
LIM-05, en docs/limitaciones.md).
