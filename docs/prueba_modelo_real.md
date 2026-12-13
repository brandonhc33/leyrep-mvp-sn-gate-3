# Prueba con el modelo real

Primera prueba del servicio con Gemini, el 13 de diciembre de 2026: el modelo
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

## Las 10 consultas de prueba

Del registro generado: 9 respondidas (una por el registro de estado, sin
modelo), una abstención y ninguna bloqueada.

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

## Lo que queda

- Gemini dentro de los contenedores sigue sin probar. El índice se construye
  dentro del contenedor y se pierde al recrearlo (ver «Problemas frecuentes» en
  el README).
- Los ataques siguen sin dirigirse al modelo real, por decisión del bloque 43:
  se prueban con modelos que se portan mal a propósito.
- La matriz de riesgos se revisó en el bloque 45 con estos resultados. R-06
  sube a 5 antes de mitigar y a 4 después, porque el error de atribución ya
  pasó con las reglas activas. El numeral leído como artículo queda como el
  riesgo R-13 y la limitación LIM-07 ([limitaciones](limitaciones.md)), y su
  prueba lo fija.
