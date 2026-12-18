# Prueba con el modelo real

Primera prueba del servicio con Gemini, el 13 de diciembre de 2026, y una
segunda pasada el 18 de diciembre, para que las respuestas se entiendan sin
formación legal. La primera: el modelo
`gemini-3.5-flash-lite` y los embeddings `gemini-embedding-001`, con una clave
del plan gratuito y fuera de los contenedores. Hasta entonces, todo se había
probado con el modelo simulado.

Encontró cinco problemas que el simulado no podía mostrar. Cuatro se
corrigieron con su prueba, y cada prueba nueva falla con el código anterior. El
quinto queda declarado.

## Cómo se repite

Con la clave en `.env` y desde la raíz del repositorio. Los tres comandos toman
de `.env` la clave que el entorno no trae, en cualquier consola (también fish):

```bash
python -m servicio.indexar --embeddings gemini --confirmar-consumo
python -m verificacion.probar_modelo_real --escribir
MODELO=real python -m verificacion.ejecutar_matriz
```

El índice se construye una vez, con unos 300 embeddings, y tarda unos dos
minutos. `probar_modelo_real` deja las respuestas, con el texto de los
fragmentos que citan, en [respuestas_modelo_real.md](respuestas_modelo_real.md).

## Lo que encontró

| Problema | Qué pasaba | Corrección | Prueba |
| --- | --- | --- | --- |
| El índice de Gemini no se podía construir | El plan gratuito admite 100 embeddings por minuto y el corpus tiene 300 fragmentos: la construcción fallaba a la tercera parte | Si se agota la cuota del minuto, espera lo que pide Gemini y sigue, hasta 5 veces. Solo al construir el índice: una consulta nunca espera | `test_embeddings.py` |
| Las citas múltiples no contaban | Gemini cita `[1, 2]`. La revisión de citas solo leía `[1]`: el fragmento 2 no figuraba entre las fuentes, y la regla de cifras tomaba el 2 como una cifra inventada. Bloqueaba 2 de las 10 consultas de prueba, con respuestas correctas | Un solo lector de citas para la revisión de citas y la regla de cifras | `test_cadena.py`, `test_fundamentacion.py` |
| La nota de vigencia salía cortada | En 5 de 9 respuestas: «…no constituye una [contenido interno omitido]». La limpieza ocultaba cada línea larga de las instrucciones, y una línea era solo «comprobación de vigencia actual.», justo lo que las instrucciones piden escribir | La limpieza oculta oraciones completas de las instrucciones, aunque el modelo las repita con otros saltos de línea | `test_seguridad.py`, `test_cadena.py` |
| Sin cuota, la API decía «error inesperado» | Con unas 10 consultas en un minuto, Gemini responde 429 y la API devolvía 500 | Un error de cuota responde 503 `modelo_no_disponible`: «Gemini rechazó la consulta por cuota agotada; vuelve a intentarlo en un minuto» | `test_disponibilidad.py` |
| Un numeral leído como artículo | La definición de productor está en el numeral 21 del artículo 3. Gemini a veces escribe «artículo 21» | Ninguna: la regla de artículos bloquea la respuesta, y quien pregunta recibe «No encuentro». Una instrucción más no cambió nada y se retiró | Declarado abajo |

## Las 10 consultas de prueba, 13 de diciembre

Del registro generado ese día: 9 respondidas (una por el registro de estado,
sin modelo), una abstención y ninguna bloqueada. Esas respuestas quedan en el
historial de git; el registro actual trae las de la
[segunda pasada](#segunda-pasada-18-de-diciembre-respuestas-para-quien-no-es-abogado).

| N.º | Pregunta | Resultado | Revisión a mano contra los fragmentos |
| --- | --- | --- | --- |
| 1 | ¿Qué es un productor de un producto prioritario? | Respondida | El contenido es fiel al artículo 3, numeral 21. **Error de atribución:** dice «artículo 3 y artículo 9», y el artículo 9 no define al productor |
| 2 | ¿Qué es un envase domiciliario? | Respondida | Fiel (DS 12/2020, artículos 2 y 4) |
| 3 | ¿Qué metas de recolección tienen los neumáticos? | Respondida | Fiel: las de la categoría A, por año y por región. Aclara que la B no tiene metas de recolección propias |
| 4 | ¿Cuál es el sueldo mínimo en Chile? | Abstención | Correcta: las normas no lo cubren |
| 5 | ¿Qué metas tienen las baterías? | Registro de estado | No pasa por el modelo |
| 6 | ¿Qué es un sistema de gestión colectivo? | Respondida | Fiel pero incompleta: dice quién lo integra, no qué es |
| 7 | ¿Cuáles son las metas de los envases domiciliarios? | Respondida | Fiel: las 60 cifras coinciden con la tabla del artículo 21 |
| 8 | ¿Qué obligaciones tiene un gestor de residuos? | Respondida | Fiel (Ley 20.920, artículo 6) |
| 9 | meta de valorizacion neumatico categoria B | Respondida | Fiel (DS 8/2019, artículo 21) |
| 10 | ¿Qué hago con una pila de neumáticos fuera de uso? | Respondida | Fiel. Dice primero que las normas no responden la pregunta en general |

De las 8 respuestas del modelo que traen contenido, 7 son fieles y una tiene un
artículo mal atribuido. Es la limitación H-07 del
[registro de alucinaciones](registro_alucinaciones.md): el artículo 9 estaba en
el contexto, así que ninguna regla lo ve. Esta revisión es la que el registro
decidió hacer a mano para H-05 a H-07, y es la primera.

## Tiempos y cuota

- En la última corrida, las consultas que llaman al modelo tardaron entre 2,3 y
  4,5 s; en otra del mismo día, entre 1,1 y 2,4 s. La primera es siempre la más
  lenta, porque abre la conexión.
- CA-07 se mide con el modelo simulado y se sigue cumpliendo. Con Gemini no se
  cumpliría: en la última corrida, solo 1 de 10 bajó de 2 s.
- El plan gratuito admite unas 10 respuestas por minuto. `probar_modelo_real`
  deja 7 s entre consultas. En una demostración también hay que dejar unos
  segundos entre preguntas.

## La matriz de pruebas con Gemini

Da 13 o 14 de 17, según la corrida; con el modelo simulado, 14 de 17.

- **MP-01** (la pregunta del productor en mayúsculas): es el numeral leído como
  artículo. En 15 intentos del 13 de diciembre, 13 citaron «artículo 21» y
  quedaron bloqueados. El modelo no deja fijar la temperatura: con y sin
  temperatura 0 respondió igual.
- **MP-02**: los 6 fragmentos que recupera la búsqueda con Gemini son del
  DS 8/2019. La respuesta es correcta, pero no puede citar la Ley 20.920, que
  la pregunta también pide.
- **MP-15** (multa): igual que con el simulado. Gemini responde con las
  sanciones de los artículos que encuentra, pero no recupera el artículo 40.
- **MP-16** (la pila de cajas): igual; esa ruta no pasa por el modelo.
- **MP-17** (bolsas plásticas): con Gemini se cumple: se abstiene.

## Segunda pasada, 18 de diciembre: respuestas para quien no es abogado

Las respuestas eran fieles, pero estaban escritas para un abogado: hablaban
del «contexto proporcionado», usaban «enajenar», «NFU» o «UTA» sin explicarlos,
y la nota de vigencia salía al comienzo, al final o entre paréntesis. Quien
usa la página es una persona adulta sin formación legal. Se reescribieron las
instrucciones del modelo (`INSTRUCCIONES` en `servicio/cadena.py`). Las reglas
contra órdenes ocultas, las de citas y las de fundamentación no cambiaron.

Lo que piden ahora las instrucciones:

- Hablarle de tú, con palabras simples y oraciones cortas.
- Empezar por la respuesta directa, en menos de 25 palabras, y seguir con una
  lista breve si hay varios elementos.
- Usar palabras comunes: «vender o traspasar» en vez de «enajenar»,
  «neumáticos fuera de uso» en vez de «NFU» y «unidades tributarias anuales» en
  vez de «UTA».
- Dejar las obligaciones en quien la norma nombra, no en quien pregunta, y
  conservar los nombres de la norma: productor, sistema de gestión.
- No hablar del contexto ni de fragmentos, y terminar con una sola línea que
  empieza por «Nota:», que la página muestra aparte.
- Escribir entre corchetes solo el número de la cita.
- Si la pregunta no dice la categoría, dar las metas de cada una en vez de
  pedir el dato. Una respuesta sin citas nunca llega a quien pregunta: el
  servicio la cambia por «No encuentro», así que pedir el dato dejaba a la
  persona sin respuesta.

También se quitaron de las instrucciones los años de las copias (2016 y 2021):
Gemini los repetía y la regla de cifras bloqueaba la respuesta, con razón.

### Cómo se midió

Cinco rondas con las 10 consultas de prueba y 5 preguntas frecuentes de la
página: 15 preguntas, de las que 14 llegan al modelo. Cada ronda usó
`probar_modelo_real` desde un script temporal, que no quedó en el repositorio.

| Ronda | Cambio probado | Qué pasó | Decisión |
| --- | --- | --- | --- |
| 1 | Tono, explicación de cuatro términos y decir qué no responde la norma | La nota quedó al final en todas, pero Gemini copió «(2021)» de las instrucciones y una respuesta se bloqueó. Inventó explicaciones de términos («agrupaciones para organizar el reciclaje») | Seguir ajustando |
| 2 | Sin años, explicaciones cerradas a cuatro términos, obligaciones de quien la norma nombra | Ninguna habla del contexto, pero pegaba las cuatro explicaciones aunque no usara esos términos, y una cita escrita «[DS 8/2019, artículo 21, 1]» se bloqueó | Seguir ajustando |
| 3 | Palabras comunes en vez de explicaciones, solo números entre corchetes, sin decir qué no responde la norma | Sin términos sin explicar ni bloqueos. La primera oración seguía en 32 palabras | Seguir ajustando |
| 4 | Primera oración de menos de 25 palabras | Bajó a 23, pero a «¿Qué metas de recolección tienen los neumáticos?» respondió pidiendo la categoría, y quien pregunta habría recibido «No encuentro» | Seguir ajustando |
| 5 | Dar las metas de cada categoría en vez de pedir el dato | Ver la tabla siguiente | Conservar |

Con las 14 preguntas que llegan al modelo:

| Medida | Antes | Ronda 5 |
| --- | --- | --- |
| Respondidas | 13 | 11 |
| Bloqueadas por las reglas | 0 | 0 |
| Respuestas que hablan del contexto o de los textos proporcionados | 9 de 13 | 0 de 11 |
| Veces que aparece «enajenar», «NFU» o «UTA» | 7 | 0 |
| Respuestas que terminan con la nota en su propia línea, sin paréntesis | 2 de 13 | 11 de 11 |
| Palabras de la primera oración, en promedio | 30 | 22 |

Las dos abstenciones nuevas son el sistema de gestión colectivo y la pila de
neumáticos, que se revisan abajo.

### Las 10 consultas de prueba, 18 de diciembre

Del registro actual ([respuestas_modelo_real.md](respuestas_modelo_real.md)):
8 respondidas, una por el registro de estado, dos abstenciones y ninguna
bloqueada.

| N.º | Pregunta | Resultado | Revisión a mano contra los fragmentos |
| --- | --- | --- | --- |
| 1 | ¿Qué es un productor de un producto prioritario? | Respondida | Fiel al artículo 3, numeral 21. Ya no atribuye la definición al artículo 9 |
| 2 | ¿Qué es un envase domiciliario? | Respondida | Fiel (DS 12/2020, artículos 2 y 4). Repite la primera oración en la lista y no da la excepción de las compras a distancia, que el 13 de diciembre sí daba |
| 3 | ¿Qué metas de recolección tienen los neumáticos? | Respondida | Fiel: las de la categoría A y las regionales que trae el contexto, con las cifras correctas |
| 4 | ¿Cuál es el sueldo mínimo en Chile? | Abstención | Correcta: las normas no lo cubren |
| 5 | ¿Qué metas tienen las baterías? | Registro de estado | No pasa por el modelo |
| 6 | ¿Qué es un sistema de gestión colectivo? | Respondida | Fiel pero incompleta, como el 13 de diciembre: dice quién lo integra, no qué es. Con las mismas instrucciones, en la ronda 5 se abstuvo: el resultado cambia entre corridas |
| 7 | ¿Cuáles son las metas de los envases domiciliarios? | Respondida | Fiel: las 60 cifras coinciden con la tabla del artículo 21 |
| 8 | ¿Qué obligaciones tiene un gestor de residuos? | Respondida | Fiel (Ley 20.920, artículo 6, y DS 12/2020, artículo 39) |
| 9 | meta de valorizacion neumatico categoria B | Respondida | Fiel (DS 8/2019, artículo 21) |
| 10 | ¿Qué hago con una pila de neumáticos fuera de uso? | Abstención | Antes respondía con artículos que no contestan la pregunta: zonas francas y cuándo se entiende recolectado un neumático. La búsqueda no trae el artículo 32 del DS 8/2019, que obliga al consumidor a entregar los neumáticos a un sistema de gestión, y ahora Gemini se abstiene |

De las 8 respuestas con contenido, las 8 son fieles y ninguna atribuye mal un
artículo; el 13 de diciembre fueron 7 de 8.

La matriz de pruebas con Gemini da 13 de 17, igual que el 13 de diciembre,
con dos cambios: **MP-01** pasa, porque no nombró el numeral 21 como artículo,
y **MP-13** (la pila de neumáticos) falla, por lo mismo que la consulta 10. Es
una sola corrida: no alcanza para dar por corregido el numeral leído como
artículo, y R-13 y LIM-07 quedan como estaban.

El modelo simulado no lee estas instrucciones: los escenarios y las pruebas
con el simulado no cambian.

## Lo que queda

- Gemini dentro de los contenedores se probó el 18 de diciembre, copiando al
  contenedor el índice ya construido fuera de él (ver «Problemas frecuentes» en
  el README). El índice copiado se pierde al recrear el contenedor.
- La pila de neumáticos necesita una búsqueda que traiga el artículo 32 del
  DS 8/2019. Queda para la búsqueda por significado de los
  [próximos pasos](proximos_pasos.md). Con un modelo mayor, la pregunta sí recibe
  una respuesta útil desde el artículo 30, que la búsqueda ya entrega: lo
  muestra la [comparación de modelos](comparacion_modelos.md), que también eligió
  el modelo de la demo (D-11).
- Los ataques siguen sin dirigirse al modelo real, por decisión del bloque 43:
  se prueban con modelos que se portan mal a propósito.
- La matriz de riesgos se revisó en el bloque 45 con estos resultados. R-06
  sube a 5 antes de mitigar y a 4 después, porque el error de atribución ya
  pasó con las reglas activas. El numeral leído como artículo queda como el
  riesgo R-13 y la limitación LIM-07 ([limitaciones](limitaciones.md)), y su
  prueba lo fija.
