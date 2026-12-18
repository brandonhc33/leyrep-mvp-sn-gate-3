# Decisiones técnicas

Cada decisión dice qué problema resolvía, qué se eligió, qué se descartó y qué
cuesta. Las limitaciones que nombra el costo (LIM-nn) están en
[limitaciones.md](limitaciones.md), y los riesgos (R-nn), en la
[matriz de riesgos](matriz_riesgos.md). Lo comprueba
`python -m verificacion.verificar_decisiones`.

Una decisión que cambia no se borra: queda como «reemplazada» y la nueva dice a
cuál reemplaza.

## D-01 Responder solo desde tres normas oficiales, citando el artículo

- **Estado:** vigente
- **Contexto:** Quien debe cumplir la Ley REP necesita saber de dónde sale cada
  respuesta, y la ficha pide norma y artículo en cada una (RF-02). Las normas con
  metas exigibles y texto estable son la Ley 20.920, el DS 12/2020 (envases) y el
  DS 8/2019 (neumáticos).
- **Decisión:** El servicio responde solo con fragmentos de esas tres normas, y
  cada afirmación lleva su cita. Si los fragmentos no alcanzan, responde «No
  encuentro esa información en las normas indexadas.» (RF-03).
- **Alternativas descartadas:** Dejar que el modelo responda con lo que sabe de la
  Ley REP: no cita y puede estar desactualizado. Indexar también el DS 22/2025
  (pilas y aparatos eléctricos) y la Res. Ex. 240/2022: es el RF-08, deseable, y
  no cupo en el plazo; esos productos los cubre el registro de estado (D-05).
- **Costo:** Lo que esas normas no dicen recibe «No encuentro», aunque la
  respuesta exista en otra norma. Una pregunta de un tema que regula otra ley
  puede recibir un artículo que comparte sus palabras (LIM-05).

## D-02 Modelo simulado por omisión

- **Estado:** vigente
- **Contexto:** Las pruebas, la demostración y la revisión del curso no pueden
  depender de red, clave ni cuota. El plan gratuito de Gemini admite unas 10
  respuestas por minuto.
- **Decisión:** Sin configurar nada, atiende un modelo simulado que devuelve el
  comienzo de los fragmentos más cercanos, con su cita. Gemini se activa con
  `MODELO=real` y la clave en `.env`.
- **Alternativas descartadas:** Gemini por omisión: cada prueba gastaría cuota,
  fallaría sin red y daría respuestas distintas en cada corrida, así que ninguna
  cifra de las baterías se podría repetir.
- **Costo:** El simulado no redacta ni entiende: si la parte que responde está al
  medio de un fragmento, no se ve (LIM-06). Los tiempos de CA-07 se miden con el
  simulado; con Gemini, solo 1 de 10 consultas bajó de 2 s.

## D-03 Fallar a la vista antes que responder con otro modelo

- **Estado:** vigente
- **Contexto:** Con `MODELO=real`, la clave puede faltar o la cuota agotarse. Si
  el servicio cambiara solo al simulado, quien consulta creería leer a Gemini.
- **Decisión:** Sin clave o sin cuota, `/salud` y `/consultas` responden 503
  `modelo_no_disponible` y dicen por qué. El simulado solo entra como respaldo con
  `PERMITIR_RESPALDO=1`, y entonces `/salud` lo declara en `modelo_activo`.
- **Alternativas descartadas:** Un respaldo silencioso al simulado: el servicio
  seguiría respondiendo, pero con otro modelo y sin que nadie lo supiera. Devolver
  500: es lo que hacía antes con la cuota agotada, y no decía qué hacer.
- **Costo:** Sin clave no hay respuestas. En una demostración con Gemini hay que
  dejar unos segundos entre preguntas, o la cuota del minuto se agota y el
  servicio responde 503.

## D-04 Índice por palabras, local

- **Estado:** vigente
- **Contexto:** El índice debe construirse sin clave, igual en cada equipo, y
  quedar dentro de la imagen de Docker.
- **Decisión:** Un índice de vectores de palabras en Chroma (`indice_normas/`),
  construido al arrancar o al crear la imagen. Con Gemini se usa otro índice, de
  embeddings, que se construye aparte.
- **Alternativas descartadas:** Los embeddings de Gemini para todo: unos 300
  embeddings con un límite de 100 por minuto, y dos minutos de construcción que
  gastan cuota. En la [bitácora de ajustes](bitacora_ajustes.md), reducir los
  verbos a su raíz (iteración 4) y pesar cada palabra por su rareza
  (iteración 7): mejoraban unos escenarios y rompían otros.
- **Costo:** No entiende el sentido: «multa» y «sanciones» no traen el artículo
  de sanciones (LIM-03), y una pregunta de otra ley recibe el artículo que
  comparte sus palabras (LIM-05). El umbral queda estrecho: 0,80, con la pregunta
  ajena más cercana a 0,802.

## D-05 Un registro de estado para los productos sin norma indexada

- **Estado:** vigente
- **Contexto:** El estado de aceites lubricantes, baterías, textiles, aparatos
  eléctricos y pilas cambia con actos que no son artículos de las tres normas:
  anteproyectos, resoluciones y decretos no indexados. La ficha pide informarlo
  sin que el modelo lo deduzca (RF-04).
- **Decisión:** Un registro propio (`datos/estado_productos.json`) con el resumen,
  la fecha, la fuente, el enlace oficial y la fecha en que una persona leyó el
  acto. Responde sin pasar por el modelo, en `GET /estado/{producto}` y cuando una
  pregunta nombra uno de esos productos.
- **Alternativas descartadas:** Dejar que el modelo deduzca el estado: inventaría
  metas que no existen. Indexar cada acto: un anteproyecto cambia antes de
  publicarse y no es una norma vigente que se pueda citar como tal.
- **Costo:** Reconoce el producto por palabras sueltas y toma «una pila de cajas»
  por el producto pilas (LIM-04). Se actualiza a mano cada vez que se publica un
  acto.

## D-06 Defensa en capas, no solo instrucciones

- **Estado:** vigente
- **Contexto:** Una pregunta puede traer órdenes para el asistente, un fragmento
  puede traer texto que parece una orden, y el modelo puede afirmar lo que los
  fragmentos no dicen. Los ataques del bloque 43 se probaron con modelos dobles que
  se portan mal a propósito.
- **Decisión:** Cuatro capas: un filtro de la entrada, el descarte de fragmentos
  con órdenes, la limpieza de la salida y las reglas de fundamentación, que cambian
  por «No encuentro» lo que los fragmentos no respaldan. Los registros guardan
  longitudes y conteos, nunca la pregunta.
- **Alternativas descartadas:** Confiar solo en las instrucciones del prompt: los
  modelos dobles las ignoran, y uno real también puede. Revisar todo a mano: no
  escala, y por eso la revisión manual quedó solo para lo que las reglas no ven.
- **Costo:** Las reglas son mecánicas. No ven una orden disfrazada (LIM-01) ni una
  afirmación sin cifras o un artículo atribuido a otra norma (LIM-02), y bloquean
  una respuesta correcta cuando Gemini lee un numeral como artículo (LIM-07).

## D-07 Dos contenedores, solo desde tu equipo

- **Estado:** vigente
- **Contexto:** La interfaz web es otra pieza (RF-05), y el servicio no tiene
  usuarios ni permisos: RF-11 quedó fuera de alcance.
- **Decisión:** Una imagen para la API y otra para la interfaz, con Docker
  Compose. La interfaz solo llama a la API y no tiene la clave. Los puertos se
  publican en 127.0.0.1.
- **Alternativas descartadas:** Servir la interfaz desde la misma API, en un solo
  contenedor: el código de la página quedaría junto a la clave. Publicar en todas
  las interfaces de red: sin autenticación, cualquiera en la red podría consultar
  y gastar la cuota.
- **Costo:** No está listo para publicarse en una red: hace falta autenticación
  antes. Son dos imágenes que construir y dos puertos que pueden estar ocupados.

## D-08 Los verificadores van en `verificacion/` y se ejecutan con `python -m`

- **Estado:** vigente
- **Contexto:** Las actividades del programa dejan cada verificador en la raíz
  del repositorio. Este proyecto tiene más de 40.
- **Decisión:** Todos van en `verificacion/` y se ejecutan desde la raíz con
  `python -m verificacion.nombre`. La diferencia está explicada en el
  [índice de la documentación](README.md).
- **Alternativas descartadas:** Dejarlos en la raíz, como las actividades: el
  servicio, la interfaz y los documentos quedarían mezclados con más de 40
  scripts.
- **Costo:** Los comandos del programa (`python verificar_x.py`) no sirven tal
  cual: hay que escribir `python -m verificacion.verificar_x`, y quien sigue las
  actividades tiene que traducirlos.

## D-09 La referencia de la API se genera ejecutando ejemplos

- **Estado:** vigente
- **Contexto:** Una referencia escrita a mano se desactualiza en cuanto cambia un
  mensaje, y la prueba de transferencia la usa como única guía junto al README.
- **Decisión:** `python -m verificacion.generar_api_md` escribe `docs/api.md`
  ejecutando cada ejemplo de `verificacion/ejemplos_api.py` contra el servicio en
  memoria, con el modelo simulado y sin `.env`. Con `--comprobar`, falla si el
  documento ya no coincide.
- **Alternativas descartadas:** Escribirla a mano: nada avisa cuando deja de ser
  cierta. Remitir solo a `/docs` de FastAPI: necesita el servicio en marcha y no
  trae respuestas reales ni los productos del registro.
- **Costo:** Cada cambio de un mensaje obliga a regenerar el documento. El
  `traza_id` se muestra abreviado, y los ejemplos que piden variables (el 503) se
  generan en memoria, no con un servicio arrancado con esas variables.

## D-10 Las pruebas que piden otra persona las hace un agente sin contexto

- **Estado:** vigente
- **Contexto:** El proyecto es individual. El programa pide a un compañero el
  diario de fricción, la verificación cruzada y la prueba de transferencia.
- **Decisión:** Las hace un agente de IA al que no se le da contexto, una
  instancia nueva cada vez, con reglas fijas: no detener procesos que no arrancó y
  no usar claves. Cada registro declara que no fue una persona.
- **Alternativas descartadas:** Hacerlas el propio autor: conoce el proyecto y no
  ve lo que falta en el documento. Inventar un compañero: el registro diría algo
  falso.
- **Costo:** Sus tiempos no son comparables con los de una persona. Lee rápido y
  conoce proyectos parecidos, así que puede pasar por alto lo que detendría a
  alguien nuevo.

## D-11 Modelo de la demo: `gemini-3.5-flash` con razonamiento low; por omisión, `gemini-3.5-flash-lite`

- **Estado:** vigente
- **Contexto:** Con `gemini-3.5-flash-lite`, 3 de 14 preguntas recibían «No
  encuentro», y dos de ellas tenían respuesta en los artículos que entregaba la
  búsqueda: el sistema colectivo de gestión y la pila de neumáticos. El 18 de
  diciembre se compararon cinco configuraciones con las mismas preguntas,
  instrucciones e índice, y se corrió la matriz de pruebas con dos de ellas
  ([comparación de modelos](comparacion_modelos.md)).
- **Decisión:** El video de la demo usa `gemini-3.5-flash` con razonamiento
  low, elegidos con `MODELO_GEMINI` y la variable nueva `RAZONAMIENTO_GEMINI`,
  sin cambiar el código. El ensayo (`ensayo_demo`) sigue con el simulado, para
  repetirse sin internet. Respondió 12 de 14 preguntas y 14 de 17 escenarios,
  con 11 s de máximo: lejos de los 30 s que espera el servicio. El código sigue
  usando `gemini-3.5-flash-lite` por omisión.
- **Alternativas descartadas:** `gemini-3.5-flash` con su propio nivel de
  razonamiento: las mejores respuestas (13 de 14), pero 18 s de mediana, y en la
  matriz 2 de 10 respuestas pasaron de 30 s y fallaron. Con razonamiento medium:
  casi tan lento, y le habló a quien pregunta como si fuera el productor.
  `gemini-pro-latest`: la misma calidad que `flash`, más lento y con fallas por
  tiempo. `gemini-3.5-flash` por omisión en el código: con el plan gratuito no
  responde, y quien revise el proyecto con su clave gratuita se quedaría sin
  modelo.
- **Costo:** Necesita la facturación activa y cobra por cada consulta. Con
  razonamiento low, la pila de neumáticos recibe «No encuentro» y una respuesta
  salió con letras de otro alfabeto: las respuestas del video se revisan antes
  de grabar. El cambio de modelo no corrige lo que viene de cómo se parten las
  normas (LIM-08).
