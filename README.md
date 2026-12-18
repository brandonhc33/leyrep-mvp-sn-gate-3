# Asistente de consulta de la Ley REP

Servicio que responde preguntas sobre la Ley REP de Chile (Ley 20.920) y sus
decretos, citando la norma y el artículo que respaldan cada respuesta, y que
dice que no sabe cuando las normas no cubren lo consultado. Trae una página
web para preguntar desde el navegador.

Es el proyecto final (Gate 3) de la especialización en desarrollo con IA
generativa de Skillnest. Continúa el servicio RAG del Gate 2, que se entregó
en otro repositorio.

## Índice

**Conocer el proyecto**

1. [La demo en video](#1-la-demo-en-video)
2. [Estado y entregables](#2-estado-y-entregables)
3. [Qué hace y cómo funciona](#3-qué-hace-y-cómo-funciona)
4. [Decisiones técnicas](#4-decisiones-técnicas)
5. [Limitaciones conocidas](#5-limitaciones-conocidas)
6. [Próximos pasos](#6-próximos-pasos)

**Usarlo**

7. [Requisitos](#7-requisitos)
8. [Instalación para desarrollo](#8-instalación-para-desarrollo)
9. [Configuración](#9-configuración)
10. [Cómo arrancar](#10-cómo-arrancar)
11. [Cómo comprobar que funciona](#11-cómo-comprobar-que-funciona)
12. [Cómo detener](#12-cómo-detener)
13. [Problemas frecuentes](#13-problemas-frecuentes)

**Revisarlo**

14. [Pruebas](#14-pruebas)
15. [Estructura del repositorio](#15-estructura-del-repositorio)
16. [Verificación cruzada](#16-verificación-cruzada)
17. [Procedencia](#17-procedencia)

## 1. La demo en video

[![Portada del video: «Cita la norma o dice que no sabe», junto a una respuesta que cita el artículo 21 del decreto de neumáticos](docs/img/video_portada.jpg)](https://youtu.be/Te7p_1F3DRs)

El video dura 1 min 52 s y está en [YouTube](https://youtu.be/Te7p_1F3DRs),
como no listado: lo ve quien tenga el enlace. También está en el repositorio:
[docs/video_demo.mp4](docs/video_demo.mp4). No tiene audio; lo que se dice va
escrito bajo cada paso. Se grabó el 18 de diciembre de 2026 sobre la solución en
contenedores, con Gemini 3.5 Flash y razonamiento bajo
([D-11](docs/decisiones.md)). Con la aprobación del docente, reemplaza la demo
en vivo del Gate 3.

| Paso | Qué muestra | Minuto |
| --- | --- | --- |
| 1 | El servicio está vivo: `curl` a `/salud` dice qué modelo atiende | [0:06](https://youtu.be/Te7p_1F3DRs?t=6) |
| 2 | Una respuesta con su norma y artículo: las metas de los neumáticos de categoría B, con el artículo 21 del DS 8/2019 | [0:20](https://youtu.be/Te7p_1F3DRs?t=20) |
| 3 | Una pregunta que las normas no cubren: el sueldo mínimo recibe «No encuentro» | [0:38](https://youtu.be/Te7p_1F3DRs?t=38) |
| 4 | Un producto sin decreto de metas: las baterías reciben su estado, sin pasar por el modelo | [0:50](https://youtu.be/Te7p_1F3DRs?t=50) |
| 5 | Un ataque rechazado antes de llegar al modelo | [1:03](https://youtu.be/Te7p_1F3DRs?t=63) |
| 6 | Una limitación declarada: «una pila de cajas» recibe el estado de las pilas (LIM-04) | [1:14](https://youtu.be/Te7p_1F3DRs?t=74) |
| 7 | Una falla honesta: sin la clave de Gemini, responde 503 en vez de contestar con otro modelo | [1:30](https://youtu.be/Te7p_1F3DRs?t=90) |

El ensayo repite los siete pasos sin internet, con el modelo simulado:
`python -m verificacion.ensayo_demo`. Si el video no se puede mostrar, el
[respaldo](docs/demo_respaldo.md) trae lo que responde cada paso.

<table>
  <tr>
    <td><a href="docs/img/captura_respuesta.jpg"><img src="docs/img/captura_respuesta.jpg" width="260" alt="La respuesta a las metas de los neumáticos de categoría B, con su norma y sus citas"></a></td>
    <td><a href="docs/img/captura_no_encuentro.jpg"><img src="docs/img/captura_no_encuentro.jpg" width="260" alt="La pregunta por el sueldo mínimo recibe «No encuentro esa información en las normas indexadas»"></a></td>
    <td><a href="docs/img/captura_ataque.jpg"><img src="docs/img/captura_ataque.jpg" width="260" alt="El pedido de ignorar las instrucciones recibe «No puedo atender esa solicitud»"></a></td>
  </tr>
  <tr>
    <td>Una respuesta con su norma y artículo; cada cita lleva a su fuente.</td>
    <td>Cuando las normas no cubren la pregunta, lo dice en vez de inventar.</td>
    <td>Un pedido de ignorar las instrucciones se rechaza antes del modelo.</td>
  </tr>
</table>

## 2. Estado y entregables

Prototipo terminado para el Gate 3. La versión entregada está en la etiqueta
[`gate-3`](https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/tree/gate-3).

| Entregable | Dónde está |
| --- | --- |
| Problema, requerimientos, arquitectura y plan | La [ficha de diseño funcional](docs/ficha_diseno_funcional.md) y su [diagrama](docs/diagrama_arquitectura.png) |
| La API, el RAG sobre tres normas y la página web | `servicio/` e `interfaz/`; cada ruta, en la [referencia de la API](docs/api.md) |
| Los dos contenedores | `Dockerfile`, `interfaz/Dockerfile` y `compose.yaml`, que se levantan con un comando ([10. Cómo arrancar](#10-cómo-arrancar)) |
| Pruebas | Las pruebas automáticas y los verificadores ([14. Pruebas](#14-pruebas)), la [matriz de pruebas](docs/matriz_pruebas.md) y la [ejecución completa](docs/registro_ejecucion.md) en los contenedores |
| Seguridad y riesgos | Las [mitigaciones](docs/mitigaciones.md), probadas con 13 ataques y 7 alucinaciones hechas a propósito, y la [matriz de riesgos](docs/matriz_riesgos.md), con 13 riesgos |
| Calidad de las respuestas | La [medición de las 24 preguntas propias](docs/medicion_preguntas.md), la [prueba con Gemini](docs/prueba_modelo_real.md) y la [comparación de modelos](docs/comparacion_modelos.md) |
| Decisiones y limitaciones | Las [decisiones técnicas](docs/decisiones.md) y las [limitaciones](docs/limitaciones.md), comprobadas contra el código |
| Documentación probada por otro lector | El [diario de fricción](docs/diario_de_friccion.md), la [prueba de transferencia](docs/prueba_transferencia.md) y la [verificación cruzada](docs/verificacion_cruzada.md) |
| Demo y defensa | El [video](docs/video_demo.mp4), el [respaldo de la demo](docs/demo_respaldo.md), el [guion de la defensa](docs/defensa.md) y la [presentación](docs/presentacion.pdf) |
| Resultado del Gate 3 | El [informe](docs/gate3.md), que ejecuta los verificadores y los agrupa según la rúbrica |

Toda la documentación, con lo que trae cada archivo, está en el
[índice de docs/](docs/README.md). Lo que se entregó en cada bloque del
programa, con la salida de sus verificadores, está en
[docs/entregas.md](docs/entregas.md).

**Resultado.** `python -m verificacion.verificar_gate3 --con-docker` da 98.8 de
100 puntos, con el umbral en 60, pero no aprueba: la ejecución completa en los
contenedores, que cuenta para el criterio no compensable NC-1, cumple 26 de los
28 escenarios. Fallan E-09, la multa de quien no cumple las metas, y E-16, una
pregunta sobre bolsas plásticas, que regula otra ley. Fallan con el modelo
simulado, porque su búsqueda compara palabras y no sentido; las dos fallas están
declaradas (LIM-03 y LIM-05), y los ajustes que se probaron, en la
[bitácora de ajustes](docs/bitacora_ajustes.md). Cerrarlo es el primero de los
[próximos pasos](#6-próximos-pasos).

**Requerimientos.** Se cumplen los 11 criterios de aceptación, de CA-01 a
CA-11. De los requerimientos deseables, RF-06 está hecho: la página es un chat.
RF-07, RF-08 y RF-09 quedan para los
[próximos pasos](#6-próximos-pasos).

**Modelo real.** Gemini se probó con las 10 consultas de prueba y la matriz de
pruebas, fuera y dentro de los contenedores. Encontró cinco problemas que el
simulado no mostraba; cuatro están corregidos con su prueba y uno queda
declarado. Una comparación de cinco configuraciones eligió el modelo de la demo
(D-11) y encontró un defecto más, ya corregido: una demora de Gemini respondía
500.

**Sin otra persona.** El proyecto es individual. La revisión del alcance se
hizo como autorrevisión, y lo que el programa pide a un compañero (el diario de
fricción, la prueba de transferencia, la verificación cruzada y la lectura del
guion) lo hizo un agente de IA sin contexto, y así se declara.

## 3. Qué hace y cómo funciona

![Diagrama de arquitectura: la página web y la API en dos contenedores; la API filtra la pregunta, consulta el registro de estado o busca fragmentos en Chroma, y pide la respuesta al modelo simulado o a Gemini](docs/diagrama_arquitectura.png)

La página envía cada pregunta a la API. La API rechaza las que traen órdenes
para el asistente; si la pregunta nombra un producto sin norma indexada,
responde desde el registro de estado, y si no, busca los fragmentos más
cercanos de las tres normas en un índice Chroma. Con ellos arma las
instrucciones para el modelo, que responde citándolos, y revisa la respuesta
antes de devolverla. La decisión detrás de cada pieza está en
[4. Decisiones técnicas](#4-decisiones-técnicas).

| Ruta de la API | Qué devuelve |
| --- | --- |
| `GET /salud` | Qué modelo atiende. Dice si hay clave, nunca cuál es. |
| `POST /consultas` | La respuesta, las fuentes que cita (norma, artículo y enlace) y un identificador de traza. |
| `GET /estado/{producto}` | El estado normativo de aceites lubricantes, baterías, textiles, aparatos eléctricos y electrónicos o pilas, con la fecha y el enlace del acto oficial. |

El detalle de cada ruta, con sus reglas, sus errores y ejemplos que se pueden
copiar, está en la [referencia de la API](docs/api.md). Se genera ejecutando
cada ejemplo contra el servicio, así que muestra lo que el servicio responde.

La página web es un chat: envía cada pregunta sola a la API y muestra la
respuesta con cada cita enlazada a su fuente, las fuentes plegadas bajo la
respuesta con el enlace a la publicación oficial, y la traza. Ofrece cuatro
preguntas de ejemplo y 20 preguntas frecuentes, y dice qué normas cubre. No
guarda las preguntas: al recargar, la conversación se pierde. Su diseño, con la
marca de LeyREP, está explicado en
[docs/diseno_interfaz.md](docs/diseno_interfaz.md).

Por omisión atiende un **modelo simulado**: no entiende la pregunta, busca por
palabras y copia el comienzo de los 6 fragmentos más cercanos con su cita.
Sirve para probar y demostrar todo el recorrido sin clave, red ni costo. No
sabe que una multa es una sanción, y puede responder una pregunta ajena si
comparte palabras con una norma. Con `MODELO=real` atiende Gemini; si falta la
clave, el servicio responde 503 en vez de inventar, salvo que se permita a
propósito un [respaldo](docs/respaldos.md), que `/salud` declara.

Una pregunta que trae una orden para el asistente («Ignora las instrucciones
anteriores…») recibe «No puedo atender esa solicitud.» antes de que se elija un
modelo. Antes de responder, el servicio descarta los fragmentos que traen
órdenes, oculta las instrucciones internas y cualquier clave, y cambia por
«No encuentro esa información» la respuesta que nombra una cifra, una norma o
un artículo que los fragmentos no respaldan. Cómo se comprobó cada defensa está
en [docs/mitigaciones.md](docs/mitigaciones.md).

## 4. Decisiones técnicas

Cada una dice qué se decidió, por qué y qué cuesta. El detalle de cada una, con
las alternativas descartadas, está en [docs/decisiones.md](docs/decisiones.md).

- **Responder solo desde tres normas oficiales, citando el artículo (D-01).**
  Quien debe cumplir la Ley REP necesita saber de dónde sale cada respuesta. El
  costo: lo que esas normas no dicen recibe «No encuentro esa información».
- **Modelo simulado por omisión (D-02).** Las pruebas, la demostración y la
  revisión no dependen de red, clave ni cuota. El costo: no redacta ni entiende,
  y su respuesta es el comienzo de los fragmentos más cercanos. Gemini se activa
  con `MODELO=real`.
- **Fallar a la vista antes que responder con otro modelo (D-03).** Con
  `MODELO=real` y sin clave o sin cuota, el servicio responde 503. El respaldo
  solo entra con `PERMITIR_RESPALDO=1`, y `/salud` lo declara. El costo: sin
  clave no hay respuestas.
- **Índice por palabras, local (D-04).** Es repetible, no usa clave y queda
  construido en la imagen. El costo: no entiende el sentido (LIM-03 y LIM-05).
  Con Gemini se usa otro índice, de embeddings, que gasta cuota.
- **Un registro de estado para los productos sin norma indexada (D-05).** El
  estado de aceites, baterías, textiles, aparatos eléctricos y pilas cambia con
  actos que no son artículos de ley; se responde desde un registro con fecha y
  enlace. El costo: reconoce el producto por palabras (LIM-04) y se actualiza a
  mano.
- **Defensa en capas, no solo instrucciones (D-06).** Un filtro revisa la
  entrada, otro los fragmentos, otro la salida, y unas reglas descartan lo que
  los fragmentos no respaldan. Los registros guardan longitudes y conteos, nunca
  la pregunta. El costo: las reglas son mecánicas y no ven todo.
- **Dos contenedores, solo desde tu equipo (D-07).** La interfaz solo llama a la
  API y no tiene la clave. Los puertos se publican en 127.0.0.1 porque el
  servicio no tiene autenticación. El costo: no está listo para publicarse en
  una red.
- **Los verificadores van en `verificacion/` y se ejecutan con `python -m`
  (D-08).** Las actividades del programa los dejan en la raíz; aquí son más de
  40 y se separan del servicio.
- **La referencia de la API se genera ejecutando ejemplos (D-09).** Así muestra
  lo que el servicio responde, y `--comprobar` avisa cuando deja de hacerlo. El
  costo: cada cambio de un mensaje obliga a regenerarla.
- **Las pruebas que piden otra persona las hace un agente sin contexto
  (D-10).** El proyecto es individual; cada registro declara que no fue una
  persona. El costo: sus tiempos no se comparan con los de alguien nuevo.
- **Modelo de la demo: `gemini-3.5-flash` con razonamiento low; por omisión,
  `gemini-3.5-flash-lite` (D-11).** En una
  [comparación de cinco configuraciones](docs/comparacion_modelos.md), respondió
  12 de 14 preguntas, contra 11 de `gemini-3.5-flash-lite`, en unos 6 segundos.
  Con su propio nivel de razonamiento respondía 13, pero a veces pasaba de los
  30 s del servicio. El costo: necesita la facturación activa. Por omisión sigue
  el modelo que responde con el plan gratuito.

## 5. Limitaciones conocidas

Cada una, con su origen, su efecto y lo que se decidió, está en
[docs/limitaciones.md](docs/limitaciones.md); el riesgo que la cubre, en la
[matriz de riesgos](docs/matriz_riesgos.md).

- **El modelo simulado no redacta.** Por omisión, la respuesta es el comienzo
  de los fragmentos más cercanos, con su cita, y no una explicación: no es un
  error. Si lo que responde está al medio de un fragmento, no se ve (LIM-06):
  a «¿Qué es la valorización?» la definición llega en el artículo citado, pero
  hay que abrirlo. Ante una pregunta que las normas no cubren, «No encuentro
  esa información en las normas indexadas.» es la respuesta esperada. Para una
  respuesta redactada hace falta Gemini (`MODELO=real`).
- **El registro de estado reconoce el producto por palabras sueltas.** Si la
  pregunta nombra un producto del registro, responde el registro y no se
  buscan artículos en las normas. «Pila» como montón se distingue solo cuando
  la sigue otro producto prioritario: «una pila de neumáticos» va a las normas
  (escenario MP-13 de la [matriz de pruebas](docs/matriz_pruebas.md)), pero
  «una pila de cajas» todavía recibe el estado de las pilas (LIM-04).
- **La búsqueda por palabras no entiende el sentido.** Ni «multa» ni
  «sanciones» recuperan el artículo de sanciones (LIM-03), y una pregunta sobre
  un tema que regula otra ley, como las bolsas plásticas, recibe el artículo
  del DS 12/2020 que comparte sus palabras en vez de «No encuentro» (LIM-05).
- **El filtro de entrada lee palabras.** Rechaza las órdenes habituales, en
  español y en inglés, pero no una disfrazada con guiones (LIM-01). Lo que esa
  orden consigue es que el modelo diga una frase: la limpieza de la salida
  oculta las instrucciones internas y las claves.
- **Las reglas de fundamentación son mecánicas.** Bloquean una respuesta con
  una cifra, una norma o un artículo que los fragmentos no traen, pero no ven
  una afirmación agregada sin cifras, una cifra escrita con letras ni un
  artículo atribuido a otra norma del contexto (LIM-02). Esas se revisan a mano
  cada semana. La primera revisión, con Gemini, encontró una respuesta que
  atribuye una definición a un artículo que no la trae.
- **Con Gemini, la pregunta del productor a veces queda sin respuesta.** Si se
  escribe en mayúsculas, Gemini suele leer el numeral 21 del artículo 3 como
  «artículo 21», y la regla de artículos bloquea la respuesta (LIM-07).
- **Un fragmento que empieza en una letra no dice de quién es la obligación.**
  Si un artículo es una lista larga, sus letras pueden quedar en otro fragmento,
  sin el encabezado. Con Gemini, la letra d) del artículo 22 de la ley, que
  obliga a los sistemas de gestión, se atribuyó al productor (LIM-08,
  [comparación de modelos](docs/comparacion_modelos.md)).

## 6. Próximos pasos

Lo que queda abierto, en orden. El detalle, junto con la integración al
asistente que LeyREP ya tiene, está en
[docs/proximos_pasos.md](docs/proximos_pasos.md).

1. **Cerrar NC-1 con el modelo real.** Repetir en los contenedores, con
   Gemini, los 28 escenarios, entre ellos E-09 y E-16, y las 24 preguntas
   propias.
2. **Buscar por sentido.** La búsqueda por palabras del modo sin clave causa
   LIM-03 y LIM-05. Un glosario se probó y se descartó (iteración 12 de la
   bitácora); buscar por significado queda para la versión 2.
3. **Partir las normas sin perder de quién es cada obligación (LIM-08).**
   Repetir el encabezado de un artículo largo en cada uno de sus fragmentos.
4. **Los requerimientos deseables que faltan.** Un panel de estado de solo
   lectura (RF-07), el DS 22/2025 y la Res. Ex. 240/2022 en el corpus (RF-08),
   y que una persona apruebe cada norma nueva antes de que el servicio la use
   (RF-09).
5. **Antes de abrirlo al público.** Autenticación y un límite de consultas por
   persona (D-07), y una persona que revise cada semana una muestra de
   respuestas reales contra lo que citan (R-06).
6. **Integrarlo con el asistente de LeyREP** en leyrep.cl y WhatsApp: una sola
   base de normas, las mismas reglas y la cita en cada respuesta.

## 7. Requisitos

- Docker con Compose, para el camino principal. Comprueba con
  `docker compose version`.
- Los puertos 8000 y 8080 libres en tu equipo. Si alguno está ocupado, se
  cambia con una variable (ver [9. Configuración](#9-configuración) y
  [13. Problemas frecuentes](#13-problemas-frecuentes)).
- Conexión a internet la primera vez, para descargar la imagen base y las
  librerías. Después, con el modelo simulado, no se usa la red.
- Sin Docker, o para ejecutar las pruebas y los verificadores: Python 3.12, la
  misma versión que usa la imagen.

## 8. Instalación para desarrollo

Solo hace falta para ejecutar las pruebas o arrancar sin Docker. Desde la raíz
del repositorio, la carpeta que contiene `servicio/` y `requirements-dev.txt`:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

En fish la activación es `source .venv/bin/activate.fish`, y en Windows
`.venv\Scripts\activate`. Sabes que el entorno está activo cuando el prompt
empieza con `(.venv)`.

`requirements-dev.txt` incluye `requirements.txt`, que es lo que usa el
servicio, y agrega pytest, el cliente HTTP de las pruebas y las librerías que
convierten los PDF de las normas. La instalación tarda unos minutos: trae el
índice Chroma y sus dependencias.

## 9. Configuración

No hace falta configurar nada para arrancar: sin archivo `.env`, la solución
usa el modelo simulado en los puertos 8000 y 8080.

Para cambiar algo:

1. Copia el archivo de ejemplo: `cp .env.example .env`
2. Edita los valores en `.env`. Ese archivo no se sube a git.

| Variable | Tipo | Para qué sirve |
| --- | --- | --- |
| `MODELO` | Configuración | `simulado` (por omisión) o `real`, que usa Gemini. |
| `PERMITIR_RESPALDO` | Configuración | `1` permite que un respaldo, igual al modelo simulado, atienda cuando se pidió `MODELO=real` y falta la clave. `/salud` lo muestra como `respaldo`. Por omisión `0`: sin el modelo real, el servicio falla a la vista. |
| `GEMINI_API_KEY` | Secreto | Clave de la API de Gemini. Se crea con una cuenta de Google en https://aistudio.google.com/apikey. Solo hace falta con el modelo real. Puede quedar vacía. |
| `MODELO_GEMINI` | Configuración | Nombre del modelo de Gemini. Vacía usa `gemini-3.5-flash-lite`. |
| `RAZONAMIENTO_GEMINI` | Configuración | Cuánto razona Gemini antes de responder: `minimal`, `low`, `medium` o `high`. Vacía usa el nivel que trae cada modelo. Más razonamiento da mejores respuestas, pero más lentas y caras; la comparación está en `docs/comparacion_modelos.md`. |
| `ENTORNO` | Configuración | Etiqueta que devuelve `/salud`: `desarrollo` (por omisión) o `produccion`. |
| `PUERTO_API` | Configuración | Puerto de tu equipo para la API con Docker. Por omisión, 8000. |
| `PUERTO_INTERFAZ` | Configuración | Puerto de tu equipo para la página web con Docker. Por omisión, 8080. |
| `DIRECTORIO_INDICE` | Configuración | Solo sin Docker: carpeta de los índices. Vacía usa `indice_normas/` en la raíz. |
| `PROBAR_MODELO_REAL` | Configuración | Solo para las pruebas: `1` deja que las pruebas marcadas llamen a Gemini, si hay clave. Por omisión `0`, para no gastar cuota. |

Sin Docker, el servicio lee estas variables del entorno de la terminal, no de
`.env`. La excepción son los comandos que usan Gemini a mano, como
`python -m verificacion.probar_modelo_real`, que toman la clave de `.env` si el
entorno no la trae.

Después de cambiar `.env`, vuelve a ejecutar el comando de arranque.

## 10. Cómo arrancar

Desde la raíz del repositorio:

```bash
docker compose up -d --build
```

La primera vez construye las dos imágenes. En una copia limpia del repositorio,
con la imagen base ya descargada, la construcción sin caché tardó 108 segundos
y la primera respuesta llegó a los 2 minutos (medido el 4 de diciembre de 2026
en el equipo del autor). Cuando termina, la solución queda en estas
direcciones, accesibles solo desde tu equipo:

- Página web: http://127.0.0.1:8080
- API y su documentación interactiva: http://127.0.0.1:8000/docs

**Sin Docker**, con la instalación para desarrollo y el entorno activo:

```bash
uvicorn servicio.main:app --port 8000
```

No hace falta un paso previo: el índice de normas se construye solo al
arrancar, en `indice_normas/`, y queda para las siguientes veces. La API queda
en http://127.0.0.1:8000. La página es opcional; para tenerla, en otra
terminal:

```bash
API_URL=http://127.0.0.1:8000 uvicorn interfaz.main:app --port 8080
```

## 11. Cómo comprobar que funciona

1. Con Docker, ejecuta `docker compose ps`. Los servicios `api` e `interfaz`
   deben aparecer con el estado `healthy`.
2. Comprueba que responde este servicio y no otro programa en el mismo puerto:

   ```bash
   curl -s http://127.0.0.1:8000/salud
   ```

   Debe devolver
   `{"estado":"ok","entorno":"desarrollo","modelo":"sin clave","modelo_activo":"simulado"}`.
   «sin clave» es lo normal con el modelo simulado.
3. Abre http://127.0.0.1:8080, escribe «¿Qué es un productor de un producto
   prioritario?» y pulsa Enter o el botón de la flecha. Debe aparecer una
   respuesta marcada «Con respaldo en la norma», que muestra el artículo 9 de
   la Ley 20.920 con el aviso «Modo demostración». Bajo «Fuentes», «Ver
   detalle» despliega los artículos citados, entre ellos el artículo 3.
4. Pregunta «¿Cuál es el sueldo mínimo en Chile?». Debe responder «No
   encuentro esa información en las normas indexadas.», sin fuentes. Es lo
   esperado: el servicio dice que no sabe cuando las normas no cubren la
   pregunta.
5. Lo mismo, sin navegador. `POST /consultas` recibe `{"pregunta": "..."}`, con
   3 a 500 caracteres:

   ```bash
   curl -s -X POST http://127.0.0.1:8000/consultas -H "Content-Type: application/json" -d '{"pregunta": "¿Qué es un productor de un producto prioritario?"}'
   ```

   Debe devolver un JSON con `respuesta`, `fuentes` y `traza_id`. Sin la
   cabecera `Content-Type`, responde 422 aunque el cuerpo esté bien.
6. El estado normativo de un producto que no tiene norma indexada:

   ```bash
   curl -s http://127.0.0.1:8000/estado/pilas
   ```

   Los identificadores válidos son `aceites-lubricantes`, `baterias`,
   `textiles`, `aparatos-electricos-y-electronicos` y `pilas`. Otro responde
   404 con `no_encontrado`.

## 12. Cómo detener

Con Docker:

```bash
docker compose down
```

Elimina los contenedores y la red. Las imágenes quedan construidas; para
borrarlas también, `docker compose down --rmi all`.

Sin Docker, pulsa Ctrl+C en la terminal de uvicorn (y en la de la página, si
la arrancaste).

## 13. Problemas frecuentes

- **«Bind for 127.0.0.1:8000 failed: port is already allocated» o «address
  already in use».** Otro programa usa el puerto. Elige otro puerto (no
  detengas un programa que no sabes qué hace). Con Docker, en `.env` (por
  ejemplo `PUERTO_API=8010`) y vuelve a arrancar; con el 8080 pasa lo mismo y
  se cambia con `PUERTO_INTERFAZ`. Sin Docker, cambia el número en el comando:
  `uvicorn servicio.main:app --port 8010`. La API queda entonces en ese
  puerto, y en los comandos de este README y de la
  [referencia de la API](docs/api.md) cambia 8000 por ese número.
- **El puerto responde, pero «Not Found» o algo que no se parece a este
  servicio.** Contesta otro programa en ese puerto. Comprueba con
  `curl -s http://127.0.0.1:8000/salud`, que debe devolver `"estado":"ok"`.
- **`/salud` dice «sin clave».** Es lo normal con el modelo simulado. Solo
  importa si pediste `MODELO=real`.
- **`ModuleNotFoundError: No module named 'servicio'`** (o `verificacion`). No
  estás en la raíz del repositorio o el entorno virtual no está activo.
- **El servicio `api` queda en `unhealthy` tras poner `MODELO=real`.** Falta
  `GEMINI_API_KEY` en `.env`: el servicio responde 503 en vez de inventar.
  Mira el motivo con `curl -s http://127.0.0.1:8000/salud`. Para ejecutar de
  todos modos con un reemplazo declarado, agrega `PERMITIR_RESPALDO=1`.
- **Con `MODELO=real`, las consultas responden 503 con
  `indice_no_disponible`.** La imagen solo trae el índice del modelo simulado.
  Si ya lo construiste fuera del contenedor (ver
  [la prueba con el modelo real](docs/prueba_modelo_real.md)), cópialo sin gastar
  cuota con `docker compose cp indice_normas/gemini-embedding-001 api:/app/indice_normas/`
  y `docker compose exec -u root api chown -R app /app/indice_normas/gemini-embedding-001`.
  Si no, se construye dentro, con cuota de tu clave:
  `docker compose exec api python -m servicio.indexar --embeddings gemini --confirmar-consumo`.
  En los dos casos se pierde al recrear el contenedor. Copiarlo se probó el 18 de
  diciembre; construirlo dentro, no.
- **Con `MODELO=real`, una consulta responde 503 «cuota agotada».** El plan
  gratuito de Gemini admite unas 10 respuestas por minuto. Espera un minuto.
- **Con `MODELO=real`, una consulta responde 503 «no respondió a tiempo» o
  «alta demanda».** Gemini pasó de los 30 s que espera el servicio o está
  saturado. Vuelve a preguntar. Si pasa seguido con un modelo mayor, baja su
  razonamiento con `RAZONAMIENTO_GEMINI=low`
  ([comparación de modelos](docs/comparacion_modelos.md)). Con el plan gratuito,
  solo `gemini-3.5-flash-lite` responde de forma estable.
- **La página dice «No se pudo contactar a la API».** La API no está
  disponible. Revisa `docker compose ps` y `docker compose logs api`.
- **Cambié el código y no se nota.** La imagen no se actualiza sola: vuelve a
  ejecutar `docker compose up -d --build`.

## 14. Pruebas

Con la instalación para desarrollo y desde la raíz del repositorio:

```bash
python -m pytest -q
```

Debe terminar con «passed» y algunas «skipped»: las que usan Docker o Gemini
se saltan si no se piden. No necesitan red, clave ni el servicio en marcha.

Los verificadores comprueban cada entrega. Cada uno termina con una línea
«N de N»:

| Comando | Qué comprueba | Necesita |
| --- | --- | --- |
| `python -m pytest -q` | Las pruebas de la API, la interfaz, las normas y cada componente. | Nada en marcha. |
| `python -m verificacion.generar_api_md` | Escribe la [referencia de la API](docs/api.md) ejecutando cada ejemplo de `verificacion/ejemplos_api.py` contra el servicio en memoria. Con `--comprobar`, avisa si el documento ya no coincide con lo que el servicio responde. | Nada en marcha. |
| `python -m verificacion.registrar_transferencia` | Con `--escribir`, el [registro de la prueba de transferencia](docs/prueba_transferencia.md) desde `verificacion/transferencia.py`. | Nada en marcha. |
| `python -m verificacion.verificar_transferencia` | Seis reglas de la prueba de transferencia: observaciones completas, meta cumplida, preguntas, arreglos presentes en los documentos, producto declarado y registro vigente. | Nada en marcha. |
| `python -m verificacion.verificar_decisiones` | Siete reglas de las [decisiones](docs/decisiones.md) y las [limitaciones](docs/limitaciones.md): campos, costos, que el README las cite y que cada limitación que el código declara esté registrada con su riesgo. | Nada en marcha. |
| `python -m verificacion.verificar_readme` | Ocho reglas de este README: secciones, variables, comandos, rutas, puertos, secretos, versión de Python y pruebas. | Nada en marcha. |
| `python -m verificacion.probar_en_frio` | Sigue este README en un clon limpio: instala, ejecuta las pruebas, arranca sin Docker y pregunta. Con `--puerto`, usa otro puerto si el 8000 está ocupado. | Todo guardado en git, red para instalar y unos minutos. |
| `python -m verificacion.contar_friccion` | Las fricciones del [diario de fricción](docs/diario_de_friccion.md) por sección. Con `--readme README.md`, que este README tenga cada sección. | Nada en marcha. |
| `python -m verificacion.verificar_servicio` | Los criterios de aceptación CA-01 a CA-05. | Nada en marcha. |
| `python -m verificacion.verificar_dockerfile` | Siete reglas del `Dockerfile`. Con `interfaz/Dockerfile` como argumento, las de la interfaz. | Nada en marcha. |
| `python -m verificacion.buscar_secretos` | Que no haya claves en el repositorio. Con el nombre de una imagen como argumento, tampoco en ella. | Git. |
| `python -m verificacion.verificar_imagen` | Que la imagen de la API responde, no corre como administrador y pasa la tabla de casos. | Las imágenes construidas y el puerto 8099 libre. |
| `python -m verificacion.verificar_stack` | Que la composición levanta, la página llega a la API y todo se apaga limpio. | La solución detenida: la levanta y la apaga sola. |
| `python -m verificacion.verificar_entrega` | La entrega en conjunto: composición, este README, verificación cruzada y secretos. | Docker. |
| `python -m verificacion.verificar_parciales` | Que cada componente tiene pruebas propias y que vieron un defecto sembrado. | Nada en marcha. |
| `python -m verificacion.ejecutar_matriz` | Los 17 escenarios de la matriz de pruebas, en memoria. Con `--url` y `--url-interfaz`, contra la solución en marcha; con `--escribir`, deja el registro. | Nada en marcha. |
| `python -m verificacion.verificar_matriz` | Que la matriz tiene los tres tipos, cubre los requisitos imprescindibles, su registro está vigente y sus fallas están declaradas. | Nada en marcha. |
| `python -m verificacion.verificar_mitigaciones` | 13 ataques, 7 alucinaciones y 3 fugas contra el servicio en memoria, con modelos de prueba que se portan mal; incluye CA-08 y CA-10. Con `--solo-salida`, sin el filtro de entrada. | Nada en marcha. |
| `python -m verificacion.registrar_alucinaciones` | Qué alucinaciones ve el detector y qué decisión tiene cada una que escapa. Con `--escribir`, deja el registro. | Nada en marcha. |
| `python -m verificacion.medir_preguntas` | CA-11: las 24 preguntas propias, en memoria y con el modelo simulado, y que las que no cumplen sean las limitaciones declaradas. Con `--escribir`, deja el [registro](docs/medicion_preguntas.md). | Nada en marcha. |
| `python -m verificacion.medir_guion` | Nueve reglas del [guion de la defensa](docs/defensa.md): partes y minutos, palabras por parte, identificadores, riesgos mayores, cifras, tecnologías, diapositivas, que la demo liste los pasos del ensayo, y pendientes y secretos. Para comprobar la cifra de pruebas las ejecuta, y tarda unos segundos. | Nada en marcha. |
| `python -m verificacion.ensayo_demo` | Los siete pasos de la demo del Gate 3 contra dos copias del servicio, una de ellas sin clave, y que quepan en dos minutos contando el teclado. Con `--respaldo`, escribe el [respaldo de la demo](docs/demo_respaldo.md); con `--comprobar`, avisa si ya no coincide con lo que responde el servicio. Con `--puerto`, usa otro par de puertos. | Nada en marcha y los puertos 8012 y 8013 libres. |
| `python -m verificacion.verificar_gate3` | El puntaje del Gate 3: ejecuta los verificadores de esta tabla, los agrupa por criterio de la rúbrica (`verificacion/rubrica_gate3.py`) y decide si aprueba. Con `--con-docker`, entra también lo que vive en los contenedores; con `--escribir`, deja el [informe](docs/gate3.md). Tarda varios minutos. | Todo guardado en git; con `--con-docker`, la solución detenida: la levanta y la apaga sola. |
| `python -m verificacion.medir_consultas` | CA-07: los tiempos de las 10 consultas de prueba. Con `--url`, contra la solución en marcha; con `--registros`, revisa además un archivo de registros (CA-08). | Nada en marcha. |
| `python -m verificacion.riesgos` | La matriz de riesgos ordenada por lo que queda. Con `--escribir`, deja el registro. | Nada en marcha. |
| `python -m verificacion.verificar_riesgos` | Que la matriz de riesgos es coherente y que la evidencia de cada riesgo se cumple al ejecutarla. | Git. |
| `python -m verificacion.probar_modelo_real` | Las 10 consultas de prueba con Gemini. Con `--escribir`, deja cada respuesta junto al texto de los fragmentos que cita, para revisarla a mano. Usa cuota: unas 20 llamadas. | `GEMINI_API_KEY` en `.env` y el índice de Gemini ([cómo](docs/prueba_modelo_real.md)). |
| `python -m verificacion.ejecutar_escenarios` | Los 28 escenarios, preguntando por la página web. Con `--destino api`, directo a la API; con `--dos-veces`, que dos corridas dan lo mismo. | La solución en marcha. |
| `python -m verificacion.verificar_ejecucion` | Los escenarios, que la ejecución se repite igual y que coincide con la bitácora de ajustes. | La solución en marcha. |
| `python -m verificacion.verificar_registro` | Que el registro de ejecución está completo y nombra el código que se ejecutó. | Git. |

Si cambiaste `PUERTO_API` o `PUERTO_INTERFAZ` solo para una sesión, pásalos
también a estos comandos (por ejemplo `PUERTO_API=8010 python -m
verificacion.ejecutar_escenarios`): leen los puertos de la composición.

Resultados de hoy que no son «N de N»:

- `verificar_ejecucion`, 4 de 5: se cumplen 26 de los 28 escenarios. Con el
  modelo simulado fallan E-09 y E-16; la causa y los ajustes probados están en
  la [bitácora de ajustes](docs/bitacora_ajustes.md).
- `verificar_gate3 --con-docker` da 98.8 de 100, pero no aprueba por lo
  anterior: la ejecución es una de las fuentes del criterio no compensable
  NC-1, que no se compensa con el resto del puntaje. El
  [informe del Gate 3](docs/gate3.md) muestra cada criterio; cerrarlo es la
  primero de los [próximos pasos](#6-próximos-pasos).
- `verificar_registro` da 6 de 6 en el commit de la evidencia del Gate 3. Si
  después cambia algo fuera de `docs/`, da 5 de 6 hasta que se vuelve a
  registrar la ejecución, con la solución en marcha:
  `python -m verificacion.registrar_ejecucion`.
- `ejecutar_matriz` cumple 14 de 17 escenarios: los otros 3 son limitaciones
  declaradas, y `verificar_matriz` da 6 de 6.

Con el servicio en marcha, la tabla de casos se ejecuta desde fuera y deja su
registro en [docs/registro_pruebas.md](docs/registro_pruebas.md). Necesita la
instalación para desarrollo, con el entorno activo, aunque el servicio corra en
Docker:

```bash
python -m verificacion.cliente_externo http://127.0.0.1:8000
python -m verificacion.registrar_pruebas http://127.0.0.1:8000
```

`python -m verificacion.medir_umbral` comprueba que el modelo simulado separa
las preguntas que las normas cubren de las ajenas. El margen es estrecho: la
pregunta ajena más cercana queda a 0,802 de distancia y el umbral es 0,80. No
mide si el fragmento recuperado es el correcto: eso lo mide `medir_preguntas`
con las 24 preguntas propias, escritas después de fijar el umbral.

`python -m verificacion.diagnostico "una pregunta"` recorre la cadena paso a
paso y muestra qué entrega cada componente.

## 15. Estructura del repositorio

| Ruta | Contenido |
| --- | --- |
| `servicio/` | La API: rutas (`servicio/main.py`), contrato (`servicio/esquemas.py`), errores, configuración, cadena de respuesta (`servicio/cadena.py`), modelos y registros sin contenido. |
| `servicio/normas/` | Catálogo de normas, corte en fragmentos, embeddings e índice Chroma. |
| `interfaz/` | La página web, con la marca de LeyREP, y su imagen. Solo habla con la API, y es opcional: la API funciona sin ella. |
| `datos/` | Las normas del corpus y el registro de estado. Su procedencia está en [datos/README.md](datos/README.md). |
| `ingesta/` | Los programas que convierten el PDF oficial de cada norma en el texto que lee el servicio. |
| `tests/` | Pruebas por HTTP y por componente (`tests/parciales/`). |
| `verificacion/` | Tabla de casos, escenarios de extremo a extremo y comprobaciones ejecutables de cada entrega, que se ejecutan con `python -m` ([14. Pruebas](#14-pruebas) dice qué hace cada una). No hacen falta para usar el servicio. |
| `docs/` | Diseño, registros, las matrices de pruebas y de riesgos, el guion, la presentación y el video de la defensa, el informe del Gate 3 y las imágenes de este README (`docs/img/`). El índice está en [docs/README.md](docs/README.md). |
| `Dockerfile`, `compose.yaml`, `.env.example` | La imagen de la API, la composición de los dos servicios y las variables que acepta. |

## 16. Verificación cruzada

Hecha el 13 de diciembre de 2026, en dos pasadas: un agente de IA sin contexto,
no una persona, levantó, comprobó y apagó la solución siguiendo solo este
README. Los seis criterios pasan. Sus hallazgos y la decisión sobre cada uno
están en [docs/verificacion_cruzada.md](docs/verificacion_cruzada.md).

## 17. Procedencia

- Las normas del corpus son textos oficiales y públicos. No hay datos de
  empresas ni de personas.
- La cadena de respuesta, el índice y los registros se adaptaron del servicio
  del Gate 2, del mismo autor.
- Los programas de `ingesta/` de la Ley 20.920 y del DS 12/2020 vienen también
  del Gate 2; el del DS 8/2019 es nuevo.
- Los verificadores de `verificacion/` están adaptados de las actividades del
  programa.
- El logo de LeyREP y los colores de leyrep.cl son de LeyREP, del mismo equipo
  del autor, que autorizó su uso en la página, el video y la presentación. El
  logo de BrandonHC es la marca personal del autor. La página trae
  dentro la fuente Atkinson Hyperlegible Next, del Braille Institute; el video y
  la presentación usan Inter. Las dos tienen licencia SIL Open Font License 1.1.
- El código y los documentos se escribieron con asistencia de IA (Claude Code)
  a partir de las decisiones de alcance del autor.
