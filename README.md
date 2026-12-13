# Asistente de consulta de la Ley REP

Servicio que responde preguntas sobre la Ley REP de Chile (Ley 20.920) y sus
decretos, citando la norma y el artículo que respaldan cada respuesta, y que
dice que no sabe cuando las normas no cubren lo consultado. Trae una página
web para preguntar desde el navegador.

Es el proyecto final (Gate 3) de la especialización en desarrollo con IA
generativa de Skillnest. Continúa el servicio RAG del Gate 2, que se entregó
en otro repositorio.

## Estado

En construcción. Al 13 de diciembre de 2026:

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
  una [matriz de riesgos](docs/matriz_riesgos.md) con 11 riesgos cuya
  evidencia se ejecuta.
- **Falta:** la medición con las 24 preguntas propias y la documentación de
  cierre. El plan por hitos está en la sección 5 de la
  [ficha](docs/ficha_diseno_funcional.md).
- **Modelo real:** Gemini se probó fuera de los contenedores con las 10
  consultas de prueba y la matriz de pruebas. Encontró cinco problemas que el
  simulado no mostraba; cuatro están corregidos con su prueba y uno queda
  declarado ([prueba con el modelo real](docs/prueba_modelo_real.md)). Dentro
  de los contenedores sigue sin probar.
- **Pendiente de otra persona:** la verificación cruzada del despliegue. La
  revisión del alcance se hizo como autorrevisión.

## Qué hace hoy

| Ruta de la API | Qué devuelve |
| --- | --- |
| `GET /salud` | Qué modelo atiende. Dice si hay clave, nunca cuál es. |
| `POST /consultas` | La respuesta, las fuentes que cita (norma, artículo y enlace) y un identificador de traza. |
| `GET /estado/{producto}` | El estado normativo de aceites lubricantes, baterías, textiles, aparatos eléctricos y electrónicos o pilas, con la fecha y el enlace del acto oficial. |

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

Cada una está en la [matriz de riesgos](docs/matriz_riesgos.md) con su
decisión.

- **El registro de estado reconoce el producto por palabras sueltas.** Si la
  pregunta nombra un producto del registro, responde el registro y no se
  buscan artículos en las normas. «Pila» como montón se distingue solo cuando
  la sigue otro producto prioritario: «una pila de neumáticos» va a las normas
  (escenario MP-13 de la [matriz de pruebas](docs/matriz_pruebas.md)), pero
  «una pila de cajas» todavía recibe el estado de las pilas (MP-16).
- **La búsqueda por palabras no entiende el sentido.** «Multa» no recupera el
  artículo de sanciones (MP-15), y una pregunta sobre un tema que regula otra
  ley, como las bolsas plásticas, recibe el artículo del DS 12/2020 que
  comparte sus palabras en vez de «No encuentro» (MP-17).
- **El filtro de entrada lee palabras.** Rechaza las órdenes habituales, en
  español y en inglés, pero no una disfrazada con guiones (ataque A-08). Lo que
  esa orden consigue es que el modelo diga una frase: la limpieza de la salida
  oculta las instrucciones internas y las claves.
- **Las reglas de fundamentación son mecánicas.** Bloquean una respuesta con
  una cifra, una norma o un artículo que los fragmentos no traen, pero no ven
  una afirmación agregada sin cifras, una cifra escrita con letras ni un
  artículo atribuido a otra norma del contexto (sondas H-05 a H-07). Esas se
  revisan a mano cada semana. La primera revisión, con Gemini, encontró una
  respuesta que atribuye una definición a un artículo que no la trae.
- **Con Gemini, la pregunta del productor a veces queda sin respuesta.** Si se
  escribe en mayúsculas, Gemini suele leer el numeral 21 del artículo 3 como
  «artículo 21», y la regla de artículos bloquea la respuesta.

## Requisitos

- Docker con Compose. Comprueba con `docker compose version`.
- Los puertos 8000 y 8080 libres en tu equipo. Si alguno está ocupado, se
  cambia con una variable (ver «Configuración»).
- Conexión a internet la primera vez, para descargar la imagen base y las
  librerías.
- Opcional, para ejecutar los verificadores y las pruebas: Python 3.12 y las
  librerías de `requirements-dev.txt`.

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
| `GEMINI_API_KEY` | Secreto | Clave de la API de Gemini, de Google AI Studio. Solo hace falta con el modelo real. Puede quedar vacía. |
| `MODELO_GEMINI` | Configuración | Nombre del modelo de Gemini. Vacía usa `gemini-3.5-flash-lite`. |
| `ENTORNO` | Configuración | Etiqueta que devuelve `/salud`: `desarrollo` (por omisión) o `produccion`. |
| `PUERTO_API` | Configuración | Puerto de tu equipo para la API. Por omisión, 8000. |
| `PUERTO_INTERFAZ` | Configuración | Puerto de tu equipo para la página web. Por omisión, 8080. |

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

## Cómo comprobar que funciona

1. Ejecuta `docker compose ps`. Los servicios `api` e `interfaz` deben
   aparecer con el estado `healthy`.
2. Abre http://127.0.0.1:8080, escribe «¿Qué es un productor de un producto
   prioritario?» y pulsa Preguntar. Debe aparecer una respuesta que empieza
   con «Respuesta simulada», y debajo una lista de fuentes que incluye
   «Ley 20.920, artículo 3».
3. Pregunta «¿Cuál es el sueldo mínimo en Chile?». Debe responder «No
   encuentro esa información en las normas indexadas.», sin fuentes.
4. Lo mismo, sin navegador:

   ```bash
   curl -s -X POST http://127.0.0.1:8000/consultas -H "Content-Type: application/json" -d '{"pregunta": "¿Qué es un productor de un producto prioritario?"}'
   ```

   Debe devolver un JSON con `respuesta`, `fuentes` y `traza_id`.

Opcional, con Python 3.12 y `pip install -r requirements-dev.txt` en un
entorno virtual. Cada comando termina con una línea «N de N»:

| Comando | Qué comprueba | Necesita |
| --- | --- | --- |
| `python -m pytest -q` | Las pruebas de la API, la interfaz, las normas y cada componente. | Nada en marcha. |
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

- `verificar_entrega`, 6 de 7: falta la verificación cruzada, que debe
  escribir otra persona.
- `verificar_ejecucion`, 4 de 5: se cumplen 26 de los 28 escenarios.
- `verificar_registro`, 5 de 6: el registro de ejecución es del 10 de
  diciembre y el código cambió después; se regenera al cierre.
- `ejecutar_matriz` cumple 14 de 17 escenarios: los otros 3 son limitaciones
  declaradas, y `verificar_matriz` da 6 de 6.

## Cómo detener

```bash
docker compose down
```

Elimina los contenedores y la red. Las imágenes quedan construidas; para
borrarlas también, `docker compose down --rmi all`.

## Problemas frecuentes

- **«Bind for 127.0.0.1:8000 failed: port is already allocated» o «address
  already in use».** Otro programa usa el puerto. Detenlo, o elige otro puerto
  en `.env` (por ejemplo `PUERTO_API=8010`) y vuelve a arrancar. La API queda
  entonces en ese puerto. Con el 8080 pasa lo mismo y se cambia con
  `PUERTO_INTERFAZ`.
- **`/salud` dice «sin clave».** Es lo normal con el modelo simulado. Solo
  importa si pediste `MODELO=real`.
- **El servicio `api` queda en `unhealthy` tras poner `MODELO=real`.** Falta
  `GEMINI_API_KEY` en `.env`: el servicio responde 503 en vez de inventar.
  Mira el motivo con `curl -s http://127.0.0.1:8000/salud`. Para ejecutar de
  todos modos con un reemplazo declarado, agrega `PERMITIR_RESPALDO=1`.
- **Con `MODELO=real`, las consultas responden 503 con
  `indice_no_disponible`.** La imagen solo trae el índice del modelo simulado.
  El de Gemini usa cuota de tu clave y se construye aparte, con
  `docker compose exec api python -m servicio.indexar --embeddings gemini --confirmar-consumo`.
  Se pierde al recrear el contenedor. Este camino no se ha probado.
- **La página dice «No se pudo contactar a la API».** La API no está
  disponible. Revisa `docker compose ps` y `docker compose logs api`.
- **Cambié el código y no se nota.** La imagen no se actualiza sola: vuelve a
  ejecutar `docker compose up -d --build`.

## Desarrollo sin contenedores

Con Python 3.12 (probado con 3.12.13), desde la raíz del repositorio:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn servicio.main:app --port 8000
```

El índice de normas se construye solo al arrancar, en `indice_normas/`. Para
la página, en otra terminal:

```bash
API_URL=http://127.0.0.1:8000 uvicorn interfaz.main:app --port 8080
```

Con el servicio en marcha, la tabla de casos se ejecuta desde fuera y deja su
registro en [docs/registro_pruebas.md](docs/registro_pruebas.md):

```bash
python -m verificacion.cliente_externo http://127.0.0.1:8000
python -m verificacion.registrar_pruebas http://127.0.0.1:8000
```

`python -m verificacion.medir_umbral` comprueba que el modelo simulado separa
las preguntas que las normas cubren de las ajenas. El margen es estrecho: la
pregunta ajena más cercana queda a 0,802 de distancia y el umbral es 0,80. No
mide si el fragmento recuperado es el correcto: eso se medirá con las 24
preguntas propias, que todavía no existen.

`python -m verificacion.diagnostico "una pregunta"` recorre la cadena paso a
paso y muestra qué entrega cada componente.

## Estructura del repositorio

| Ruta | Contenido |
| --- | --- |
| `servicio/` | La API: rutas (`servicio/main.py`), contrato (`servicio/esquemas.py`), errores, configuración, cadena de respuesta (`servicio/cadena.py`), modelos y registros sin contenido. |
| `servicio/normas/` | Catálogo de normas, corte en fragmentos, embeddings e índice Chroma. |
| `interfaz/` | La página web y su imagen. Solo habla con la API. |
| `datos/` | Las normas del corpus y el registro de estado. Su procedencia está en [datos/README.md](datos/README.md). |
| `ingesta/` | Los programas que convierten el PDF oficial de cada norma en el texto que lee el servicio. |
| `tests/` | Pruebas por HTTP y por componente (`tests/parciales/`). |
| `verificacion/` | Tabla de casos, escenarios de extremo a extremo y comprobaciones ejecutables de cada entrega. |
| `docs/` | Diseño, registros, las matrices de pruebas y de riesgos y, más adelante, la defensa. El índice está en [docs/README.md](docs/README.md). |
| `Dockerfile`, `compose.yaml`, `.env.example` | La imagen de la API, la composición de los dos servicios y las variables que acepta. |

## Verificación cruzada

Pendiente. Otra persona debe levantar la solución siguiendo solo este README
y dejar su registro en la carpeta de documentos.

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
