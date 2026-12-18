# Comparación de modelos de Gemini

El 18 de diciembre se comparó el modelo por omisión, `gemini-3.5-flash-lite`,
con modelos mayores de Gemini. La pregunta era si el chat responde mejor con
otro modelo, y cuánto más tarda. Todas las mediciones usan las mismas 15
preguntas, las mismas instrucciones (las de la
[segunda pasada](prueba_modelo_real.md#segunda-pasada-18-de-diciembre-respuestas-para-quien-no-es-abogado)),
el mismo índice de embeddings y la misma cadena del servicio. Lo reproduce
`python -m verificacion.comparar_modelos`, y las respuestas de cada medición,
con los artículos que citan, están en [comparacion_modelos/](comparacion_modelos/).

## Por qué

Con `gemini-3.5-flash-lite`, 3 de las 14 preguntas que llegan al modelo
recibían «No encuentro». Una lo merece: el sueldo mínimo, que las normas no
tratan. Las otras dos tenían respuesta en lo que entregaba la búsqueda:

- la del sistema colectivo de gestión, con los artículos 12, 13 y 19 del
  DS 12/2020;
- la pila de neumáticos, con el artículo 30 del DS 8/2019.

La búsqueda es la misma para todos los modelos, y los modelos mayores
respondieron esas dos preguntas con esos artículos. Lo que faltaba no era el
contexto, sino un modelo que lo aprovechara.

## Cómo se midió

- **Las preguntas:** las 10 de prueba (`verificacion/consultas_prueba.py`) y 5
  de las preguntas frecuentes de la página. La de las baterías la responde el
  registro de estado sin llamar al modelo, así que llegan al modelo 14.
- **La cadena:** cada pregunta pasa por `logica.responder`, como en el
  servicio. Incluye la búsqueda, las instrucciones, la revisión de citas y las
  reglas de fundamentación.
- **El nivel de razonamiento:** se elige con la variable nueva
  `RAZONAMIENTO_GEMINI`. Sin ella, cada modelo usa el suyo.
- **Los intentos:** el servicio intenta una vez y espera 30 segundos. La
  medición reintenta hasta 4 veces, con 25 segundos entre intentos, para tener
  la respuesta de cada modelo. Una pregunta que necesitó otro intento habría
  mostrado un error en la página; la tabla las cuenta.
- **Las repeticiones:** una medición por configuración. Una misma pregunta
  puede salir distinta en otra corrida (ver la segunda pasada).

## Con el plan gratuito, los modelos mayores no responden

La primera medición de `gemini-3.5-flash`, con la clave en el plan gratuito, no
avanzó: cada pregunta fallaba y se reintentaba. Para saber por qué, se hizo una
llamada corta a cada modelo:

| Modelo | Con el plan gratuito |
| --- | --- |
| `gemini-3.5-flash-lite` | Responde en 1,5 s |
| `gemini-3.5-flash` | 503: el modelo tiene alta demanda |
| `gemini-3.6-flash` | 429: cuota agotada |
| `gemini-3.7-flash`, `gemini-3.8-flash`, `gemini-flash-latest` | No responden en 25 s |
| `gemini-pro-latest` (`gemini-3.1-pro`) | 429: el plan gratuito le da un límite de 0 |

El dueño de la clave activó la facturación en Google AI Studio. Con ella,
`gemini-3.5-flash` respondió en 2,8 s y `gemini-pro-latest` en 4,9 s a la misma
llamada corta. Las mediciones de la tabla se hicieron después, salvo la de
`gemini-3.5-flash-lite`, que es la ronda 5 de la segunda pasada y se hizo con
el plan gratuito.

Cada medición usa unos 45.000 tokens de entrada, más los de razonamiento. El
costo en dinero no se midió.

## Resultados

Las cifras se calculan del texto de cada respuesta. La fidelidad a las normas
no sale en la tabla: está en la revisión a mano, más abajo.

<!-- tabla: python -m verificacion.comparar_modelos --tabla -->
| | `gemini-3.5-flash-lite` | `gemini-3.5-flash` | `gemini-3.5-flash`, razonamiento medium | `gemini-3.5-flash`, razonamiento low | `gemini-pro-latest` |
| --- | --- | --- | --- | --- | --- |
| Fecha de la medición | 2026-12-18 | 2026-12-18 | 2026-12-18 | 2026-12-18 | 2026-12-18 |
| Respondidas | 11 de 14 | 13 de 14 | 13 de 14 | 12 de 14 | 12 de 14 |
| «No encuentro» (abstenciones) | 3 | 1 | 1 | 2 | 1 |
| Bloqueadas por la revisión de citas | 0 | 0 | 0 | 0 | 0 |
| Necesitaron más de un intento | sin dato | 0 | 1 | 0 | 2 |
| Sin respuesta tras 4 intentos | 0 | 0 | 0 | 0 | 1 |
| Segundos por respuesta, mediana | 4,1 | 18,4 | 14,7 | 6,5 | 22,7 |
| Segundos por respuesta, máximo | 6,9 | 25,0 | 26,5 | 11,0 | 28,3 |
| Respuestas que hablan del «contexto» | 0 | 0 | 0 | 0 | 0 |
| Términos sin traducir (NFU, UTA, enajenar) | 0 | 0 | 0 | 0 | 0 |
| Respuestas que terminan con la nota | 11 de 11 | 13 de 13 | 13 de 13 | 12 de 12 | 12 de 12 |
| Palabras de la primera oración, promedio | 22 | 21 | 19 | 20 | 19 |
| Respuestas con letras de otro alfabeto | 0 | 0 | 0 | 1 | 0 |
<!-- fin de la tabla -->

En las cinco configuraciones, ninguna respuesta habla del «contexto» ni usa
términos sin traducir, y todas terminan con la nota. Las instrucciones de la
segunda pasada funcionan con cualquiera de estos modelos.

## Revisión a mano

Cada respuesta se leyó contra el texto de los fragmentos que cita. Las cifras
las comprueba además la regla de cifras inventadas, que no bloqueó ninguna.

Las preguntas en que los modelos se separan:

| Pregunta | `flash-lite` | `flash` | `flash`, medium | `flash`, low | `pro-latest` |
| --- | --- | --- | --- | --- | --- |
| Sistema colectivo de gestión | «No encuentro» | Lo integran solo productores; los requisitos del art. 13 y la garantía de 1.000 UTM | Igual que `flash` | Solo que lo integran productores | Igual que `flash` |
| Pila de neumáticos | «No encuentro» | La tienda los recibe sin costo al comprar nuevos (art. 30) | Igual que `flash` | «No encuentro» | Igual que `flash` |
| Obligaciones de los consumidores | Correcta | Correcta | Correcta | Correcta, con una palabra en letras cirílicas | Sin respuesta tras 4 intentos |

Lo que se encontró:

1. **El artículo 22 de la ley se atribuye al productor, en casi todos.** A
   «¿Qué es la responsabilidad extendida del productor?», cuatro de las cinco
   configuraciones dicen que el productor debe entregar la información
   adicional que pidan el Ministerio o la Superintendencia (art. 22, letra d).
   Esa letra es una obligación de los sistemas de gestión. El fragmento empieza
   en «d)», sin el encabezado «Todo sistema de gestión deberá»: el modelo no
   tiene cómo saber de quién es. Lo comparten todos los modelos, así que no se
   arregla cambiando de modelo. Queda declarado en
   [limitaciones](limitaciones.md) (LIM-08).
2. **`flash`, razonamiento medium, le habla a quien pregunta como si fuera el
   productor:** «la información adicional que te soliciten». Las instrucciones
   piden lo contrario.
3. **`flash` simplifica de más una fórmula.** En el sistema colectivo dice que
   «el valor total del sistema corresponde a la suma del valor de cada uno de
   los productores». El artículo 22 del DS 12/2020 habla de una variable de la
   fórmula de la garantía, no del valor del sistema.
4. **`flash`, razonamiento low, escribió «valorзировать»:** la mitad de la
   palabra en letras cirílicas. La tabla lo cuenta como «letras de otro
   alfabeto».
5. **`pro-latest` falla por tiempo.** Dos preguntas necesitaron más de un
   intento y una quedó sin respuesta tras cuatro. En una primera corrida,
   cortada antes de terminar, otras dos preguntas también necesitaron reintentos.
   En la página, cada una habría mostrado un error.

Fuera de eso, las respuestas dicen lo que dicen los artículos que citan.

## La matriz de pruebas con `gemini-3.5-flash`

La [matriz de pruebas](matriz_pruebas.md) se corrió contra los contenedores, por
la API y la página, con `gemini-3.5-flash` con su propio nivel de razonamiento y
con razonamiento low. `gemini-3.5-flash-lite` dio 13 de 17 en la segunda pasada.

| | `flash-lite` | `flash` | `flash`, low |
| --- | --- | --- | --- |
| Escenarios cumplidos | 13 de 17 | 11 de 17 | 14 de 17 |
| Fallan por la búsqueda o el registro de estado | MP-02, MP-15, MP-16 | MP-15, MP-16 | MP-02, MP-15, MP-16 |
| Fallan porque Gemini pasó de 30 s | Ninguno | MP-02 y MP-08: la API respondió 500 | Ninguno |
| Otros | MP-13: la pila de neumáticos, sin respuesta | MP-03 y MP-09: el cliente perdió la conexión que la API cerró tras cada 500 | Ninguno |
| Respuesta más lenta | Sin dato | 30,3 s, cortada | 9,4 s |

MP-02, MP-15 y MP-16 fallan con cualquier modelo: la búsqueda no trae la Ley
20.920 en MP-02 ni el artículo 40 en MP-15, y MP-16 no pasa por el modelo
(LIM-03 y LIM-04).

La matriz encontró dos defectos que las preguntas de la comparación no
mostraron:

1. **Una demora de Gemini respondía 500.** Con un límite de 30 s, Google corta
   la llamada con un 504 `DEADLINE_EXCEEDED`, y la API respondía «error
   inesperado». Ahora responde 503 `modelo_no_disponible` y dice que Gemini no
   respondió a tiempo, igual que con la cuota agotada (D-03). La alta demanda
   (503 `UNAVAILABLE`) también. Lo fijan dos pruebas en
   `tests/test_disponibilidad.py`.
2. **La matriz esperaba 10 s.** `gemini-3.5-flash` tarda más, y la primera
   corrida falló por eso en cuatro escenarios. Ahora espera 45 s, más que los
   40 de la página.

Los 28 escenarios de la ejecución completa, por la página y con razonamiento
low, dan 25 de 28: uno menos que con el modelo simulado, que es con el que se
mide la evidencia del Gate. El detalle está en la
[bitácora de ajustes](bitacora_ajustes.md).

En la comparación, `gemini-3.5-flash` no pasó de 25 s. En la matriz, una hora
después, 2 de 10 respuestas pasaron de 30 s. Con su propio nivel de
razonamiento, el tiempo depende de la demanda, y el límite queda justo.

## Qué se eligió

- **Para la demo y el video: `gemini-3.5-flash` con razonamiento low**
  (`RAZONAMIENTO_GEMINI=low`). Es el único de los modelos mayores que queda
  lejos del límite de 30 s: 6,5 s de mediana y 11 de máximo en la comparación,
  y 9,4 s de máximo en la matriz, sin fallas por tiempo. Responde más que
  `flash-lite`: 12 de 14 preguntas y 14 de 17 escenarios.
- **Lo que cuesta:** con razonamiento low, la pila de neumáticos vuelve a
  recibir «No encuentro», y una respuesta salió con letras de otro alfabeto.
  Antes de grabar, conviene revisar cada respuesta que se va a mostrar.
- **Descartado, `flash` con su propio nivel:** da las mejores respuestas (13 de
  14), pero tarda 18 s de mediana, y en la matriz 2 de 10 respuestas pasaron de
  30 s. En una conversación, un error cada cinco preguntas pesa más que una
  respuesta de más.
- **Descartado, razonamiento medium:** casi tan lento como el anterior (15 s de
  mediana y 26 de máximo), con un reintento y la respuesta que habla de «te».
- **Descartado, `gemini-pro-latest`:** la misma calidad que `flash`, más lento
  (23 s de mediana) y con fallas por tiempo.
- **Por omisión sigue `gemini-3.5-flash-lite`.** Es el único de estos que
  responde con el plan gratuito: quien revise el proyecto con su propia clave
  gratuita tendría un modelo que no responde.

Para levantar la solución con el modelo elegido, sin tocar `.env`:

```bash
MODELO=real MODELO_GEMINI=gemini-3.5-flash RAZONAMIENTO_GEMINI=low docker compose up -d --build --wait
```

Después, el índice de Gemini se copia al contenedor como dice el README, en
«Problemas frecuentes».

## Lo que esta comparación no demuestra

- Es una corrida por configuración, con 14 preguntas. Diferencias de una
  pregunta pueden ser azar.
- Los tiempos dependen de la demanda en Google a esa hora: `pro-latest` y
  `flash`, medium, recibieron errores 504 que otra hora quizá no tendrían, y
  `flash` no tuvo ninguno en la comparación y dos en la matriz.
- No mide el costo en dinero ni el consumo de tokens de razonamiento.
- La medición de `flash-lite` se hizo con el plan gratuito, y las demás con
  facturación.

Para repetirla, con la facturación activa:

```bash
python -m verificacion.comparar_modelos --medir gemini-3.5-flash
python -m verificacion.comparar_modelos --medir gemini-3.5-flash --razonamiento low
python -m verificacion.comparar_modelos --tabla
```
