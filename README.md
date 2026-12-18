# Asistente de consulta de la Ley REP

Servicio que responde preguntas sobre la Ley REP de Chile (Ley 20.920) y sus
decretos, citando la norma y el artículo que respaldan cada respuesta, y que
dice que no sabe cuando las normas no cubren lo consultado. Trae una página
web para preguntar desde el navegador.

Es el proyecto final (Gate 3) de la especialización en desarrollo con IA
generativa de Skillnest. Continúa el servicio RAG del Gate 2, que se entregó
en otro repositorio.

## Estado

En construcción. Al 17 de diciembre de 2026:

- **Hecho:** el diseño (ficha, diagrama y verificadores); la API con sus tres
  rutas sobre tres normas (la Ley 20.920, el DS 12/2020 de envases y el
  DS 8/2019 de neumáticos); la página web; los dos contenedores, que se
  levantan con un comando; y una ejecución completa con 28 escenarios, de los
  que se cumplen 26. Los dos que fallan y su causa están en la
  [bitácora de ajustes](docs/bitacora_ajustes.md). Una
  [matriz de pruebas](docs/matriz_pruebas.md) con 17 escenarios válidos,
  inválidos y de borde: se cumplen 14, uno encontró un defecto ya corregido y
  los otros 3 son limitaciones declaradas. Las defensas contra la inyección,
  las respuestas sin respaldo y la fuga de datos, comprobadas con 13 ataques y
  7 alucinaciones hechas a propósito ([mitigaciones](docs/mitigaciones.md)), y
  una [matriz de riesgos](docs/matriz_riesgos.md) con 13 riesgos cuya
  evidencia se ejecuta. Este README, comprobado con ocho reglas y con una
  prueba en frío que lo sigue en un clon limpio; lo que le faltaba salió de un
  [diario de fricción](docs/diario_de_friccion.md). Una
  [referencia de la API](docs/api.md) generada al ejecutar sus ejemplos, y una
  [prueba de transferencia](docs/prueba_transferencia.md): un lector sin
  contexto llegó a la primera respuesta solo con este README y esa referencia.
  Las [decisiones técnicas](docs/decisiones.md) y las
  [limitaciones](docs/limitaciones.md), comprobadas contra el código. La
  [verificación cruzada](docs/verificacion_cruzada.md) del despliegue, hecha
  por un agente sin contexto con solo este README, y la
  [medición de las 24 preguntas propias](docs/medicion_preguntas.md), que
  cumple CA-11. El [guion de la defensa](docs/defensa.md), con sus cifras e
  identificadores comprobados contra el proyecto.
- **Falta:** el cierre del Gate 3: el ensayo de la demostración y el
  verificador del Gate. El plan por hitos está en la sección 5 de la
  [ficha](docs/ficha_diseno_funcional.md).
- **Modelo real:** Gemini se probó fuera de los contenedores con las 10
  consultas de prueba y la matriz de pruebas. Encontró cinco problemas que el
  simulado no mostraba; cuatro están corregidos con su prueba y uno queda
  declarado ([prueba con el modelo real](docs/prueba_modelo_real.md)). Dentro
  de los contenedores sigue sin probar.
- **Sin otra persona:** el proyecto es individual. La revisión del alcance se
  hizo como autorrevisión, y lo que el programa pide a un compañero (el diario
  de fricción, la prueba de transferencia, la verificación cruzada y la lectura
  del guion) lo hizo un agente de IA sin contexto, y así se declara.

## Qué hace hoy

| Ruta de la API | Qué devuelve |
| --- | --- |
| `GET /salud` | Qué modelo atiende. Dice si hay clave, nunca cuál es. |
| `POST /consultas` | La respuesta, las fuentes que cita (norma, artículo y enlace) y un identificador de traza. |
| `GET /estado/{producto}` | El estado normativo de aceites lubricantes, baterías, textiles, aparatos eléctricos y electrónicos o pilas, con la fecha y el enlace del acto oficial. |

El detalle de cada ruta, con sus reglas, sus errores y ejemplos que se pueden
copiar, está en la [referencia de la API](docs/api.md). Se genera ejecutando
cada ejemplo contra el servicio, así que muestra lo que el servicio responde.

La página web envía la pregunta a la API y muestra la respuesta, sus fuentes
con enlace a la publicación oficial y la traza. No guarda las preguntas.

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

## Limitaciones conocidas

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

## Requisitos

- Docker con Compose, para el camino principal. Comprueba con
  `docker compose version`.
- Los puertos 8000 y 8080 libres en tu equipo. Si alguno está ocupado, se
  cambia con una variable (ver «Configuración» y «Problemas frecuentes»).
- Conexión a internet la primera vez, para descargar la imagen base y las
  librerías. Después, con el modelo simulado, no se usa la red.
- Sin Docker, o para ejecutar las pruebas y los verificadores: Python 3.12, la
  misma versión que usa la imagen.

## Instalación para desarrollo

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

## Configuración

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

## Cómo arrancar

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

## Cómo comprobar que funciona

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
   prioritario?» y pulsa Preguntar. Debe aparecer una respuesta que empieza
   con «Respuesta simulada», y debajo una lista de fuentes que incluye
   «Ley 20.920, artículo 3».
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

## Cómo detener

Con Docker:

```bash
docker compose down
```

Elimina los contenedores y la red. Las imágenes quedan construidas; para
borrarlas también, `docker compose down --rmi all`.

Sin Docker, pulsa Ctrl+C en la terminal de uvicorn (y en la de la página, si
la arrancaste).

## Pruebas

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
| `python -m verificacion.medir_guion` | Ocho reglas del [guion de la defensa](docs/defensa.md): partes y minutos, palabras por parte, identificadores, riesgos mayores, cifras, tecnologías, diapositivas, pendientes y secretos. Para comprobar la cifra de pruebas las ejecuta, y tarda unos segundos. | Nada en marcha. |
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

- `verificar_ejecucion`, 4 de 5: se cumplen 26 de los 28 escenarios.
- `verificar_registro`, 5 de 6: el registro de ejecución es del 10 de
  diciembre y el código cambió después; se regenera al cierre.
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

## Problemas frecuentes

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
  El de Gemini usa cuota de tu clave y se construye aparte, con
  `docker compose exec api python -m servicio.indexar --embeddings gemini --confirmar-consumo`.
  Se pierde al recrear el contenedor. Este camino no se ha probado.
- **Con `MODELO=real`, una consulta responde 503 «cuota agotada».** El plan
  gratuito de Gemini admite unas 10 respuestas por minuto. Espera un minuto.
- **La página dice «No se pudo contactar a la API».** La API no está
  disponible. Revisa `docker compose ps` y `docker compose logs api`.
- **Cambié el código y no se nota.** La imagen no se actualiza sola: vuelve a
  ejecutar `docker compose up -d --build`.

## Decisiones técnicas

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

## Estructura del repositorio

| Ruta | Contenido |
| --- | --- |
| `servicio/` | La API: rutas (`servicio/main.py`), contrato (`servicio/esquemas.py`), errores, configuración, cadena de respuesta (`servicio/cadena.py`), modelos y registros sin contenido. |
| `servicio/normas/` | Catálogo de normas, corte en fragmentos, embeddings e índice Chroma. |
| `interfaz/` | La página web y su imagen. Solo habla con la API, y es opcional: la API funciona sin ella. |
| `datos/` | Las normas del corpus y el registro de estado. Su procedencia está en [datos/README.md](datos/README.md). |
| `ingesta/` | Los programas que convierten el PDF oficial de cada norma en el texto que lee el servicio. |
| `tests/` | Pruebas por HTTP y por componente (`tests/parciales/`). |
| `verificacion/` | Tabla de casos, escenarios de extremo a extremo y comprobaciones ejecutables de cada entrega, que se ejecutan con `python -m` (la sección «Pruebas» dice qué hace cada una). No hacen falta para usar el servicio. |
| `docs/` | Diseño, registros, las matrices de pruebas y de riesgos y el guion de la defensa. El índice está en [docs/README.md](docs/README.md). |
| `Dockerfile`, `compose.yaml`, `.env.example` | La imagen de la API, la composición de los dos servicios y las variables que acepta. |

## Verificación cruzada

Hecha el 13 de diciembre de 2026, en dos pasadas: un agente de IA sin contexto,
no una persona, levantó, comprobó y apagó la solución siguiendo solo este
README. Los seis criterios pasan. Sus hallazgos y la decisión sobre cada uno
están en [docs/verificacion_cruzada.md](docs/verificacion_cruzada.md).

## Procedencia

- Las normas del corpus son textos oficiales y públicos. No hay datos de
  empresas ni de personas.
- La cadena de respuesta, el índice y los registros se adaptaron del servicio
  del Gate 2, del mismo autor.
- Los programas de `ingesta/` de la Ley 20.920 y del DS 12/2020 vienen también
  del Gate 2; el del DS 8/2019 es nuevo.
- Los verificadores de `verificacion/` están adaptados de las actividades del
  programa.
- El código y los documentos se escribieron con asistencia de IA (Claude Code)
  a partir de las decisiones de alcance del autor.
