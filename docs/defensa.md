# Guion de la defensa técnica

Duración: 9 minutos, más las preguntas. El curso fija 8; la parte de riesgos
tiene un minuto más para mostrar la matriz completa, y el autor decidió pasarse
ese minuto. Se habla a 130 palabras por minuto. Con la aprobación del docente,
la demo se muestra en un video grabado y no en vivo. Después de las 9
diapositivas hay un anexo de 4, que no se presenta: se muestra si una pregunta
lo pide.

Cada parte tiene sus puntos «En corto», para repasar y armar las diapositivas, y
después «Lo que se dice», el texto que se lee en voz alta. Solo ese texto cuenta
para el tiempo: las listas no se leen. Los identificadores entre paréntesis, como
(D-04) o (LIM-02), tampoco se dicen: van en las diapositivas, para que el jurado
los busque en el repositorio.
`python -m verificacion.medir_guion` comprueba las partes y su tiempo, que cada
identificador y cada cifra existan en el proyecto, que la parte de riesgos nombre
los de mayor riesgo residual y que la demo liste los pasos que ensaya
`python -m verificacion.ensayo_demo`.

## 1. Problema (1 min)

#### En corto

- La Ley REP obliga a quien pone en el mercado chileno ciertos productos, como envases o neumáticos, a hacerse cargo de sus residuos.
- Una empresa necesita saber si la ley la alcanza, qué debe hacer y en qué norma lo dice.
- Hoy se busca a mano: la ley y el decreto de envases suman más de cien artículos.
- Unas 20 consultas por semana, de unos 20 minutos cada una (estimación), y la respuesta cambia según quién conteste.
- El servicio responde en segundos y cita la norma y el artículo.
- Lo que más importa es que no invente: si las normas no cubren la pregunta, dice «No encuentro esa información».

#### Lo que se dice

La Ley REP, de responsabilidad extendida del productor, obliga a quien pone en
el mercado chileno ciertos productos, como envases o neumáticos, a hacerse cargo
de sus residuos. Una empresa necesita saber si la ley la alcanza, qué debe hacer
y en qué norma lo dice. Hoy se busca a mano: entre la ley y el decreto de
envases hay más de cien artículos. Estimo unas veinte consultas por semana, de
unos veinte minutos cada una, y la respuesta cambia según quién conteste.
Construí un servicio que responde en segundos citando la norma y el artículo. Lo
que más pesa no es la rapidez: es que no invente. Si las normas no cubren la
pregunta, dice «No encuentro esa información», y eso vale más que una respuesta
convincente y falsa.

## 2. Arquitectura (2 min)

#### En corto

- Dos contenedores de Docker que se levantan con un comando y solo se abren desde el mismo computador (D-07): la API, hecha con FastAPI, y la página web.
- Responde solo desde tres normas, la Ley 20.920, el DS 12/2020 de envases y el DS 8/2019 de neumáticos, y siempre cita el artículo (D-01).
- Etapa 1, el filtro: rechaza las órdenes al asistente, como «ignora tus instrucciones», antes de que lleguen al modelo.
- Etapa 2, el registro de estado: si la pregunta nombra un producto cuyas metas no están en las tres normas, como las baterías, responde con la fecha y el enlace oficial, sin pasar por el modelo (D-05).
- Etapa 3, la búsqueda: trae los fragmentos más parecidos a la pregunta, por palabras y sin internet con el simulado, por sentido con Gemini; si ninguno se parece lo bastante, no hay nada que citar (D-04).
- Etapa 4, el modelo y las reglas: el modelo redacta citando los fragmentos, y si nombra una cifra, una norma o un artículo que no está en ellos, la respuesta pasa a «No encuentro» (D-06).
- El modelo es Gemini o uno simulado; el simulado atiende por omisión, para que las pruebas y el ensayo de la demo no dependan de internet (D-02). El video usa Gemini 3.5 Flash con razonamiento bajo, elegido entre cinco configuraciones (D-11).
- Si se pide Gemini y falta su clave, responde con un error que lo dice, en vez de cambiar de modelo sin avisar (D-03).
- Lo comprueban 355 pruebas automáticas.

#### Lo que se dice

Son dos contenedores de Docker que se levantan con un solo comando y que solo se
abren desde el mismo computador (D-07): la API, hecha con FastAPI, y una página
web de chat para hacer las preguntas. El servicio responde solo desde tres
normas oficiales, la Ley 20.920 y los decretos de envases y de neumáticos, y
siempre cita el artículo (D-01). Una pregunta pasa por cuatro etapas. Primero,
un filtro rechaza las órdenes dirigidas al asistente, como «ignora tus
instrucciones», antes de que lleguen al modelo de lenguaje. Segundo, si la
pregunta nombra un producto cuyas metas no están en estas tres normas, como las
baterías, responde un registro con el estado de su regulación, la fecha y el
enlace oficial, sin pasar por el modelo (D-05). Tercero, una búsqueda trae los
fragmentos más parecidos a la pregunta: por palabras con el simulado, por
sentido con Gemini; si ninguno se parece lo bastante, no hay nada que citar
(D-04). Cuarto, el modelo redacta citando esos fragmentos, y unas reglas revisan
la respuesta: si nombra una cifra, una norma o un artículo que no está en ellos,
la cambian por «No encuentro» (D-06). El modelo puede ser Gemini, de Google, o
uno simulado que solo muestra los fragmentos; el simulado atiende por omisión,
para que las pruebas no dependan de internet (D-02). El video usa Gemini (D-11).
Si se pide Gemini y falta su clave, el servicio responde con un error que lo
dice, en vez de contestar con otro modelo sin avisar (D-03). Lo comprueban 355
pruebas automáticas.

## 3. Riesgos y límites (3 min)

#### En corto

- La matriz: 13 riesgos, cada uno con su probabilidad y su impacto, de 1 a 5, antes y después de mitigar.
- Mitigar bajó la probabilidad de 8, pero no su impacto: hace menos probable que pase, no menos grave si pasa. Seis mitigaciones están verificadas con una prueba que se ejecuta; dos son parciales (R-01 y R-06).
- Cinco riesgos quedaron aceptados y declarados, sin mitigación (R-09 a R-13).
- Antes de mitigar: 3 críticos, 3 altos y 7 medios. Después: 1 crítico, 3 altos, 8 medios y 1 bajo. Cada viernes una persona revisa R-01, R-06, R-11 y R-13.
- Cuatro siguen altos después de mitigarlos: R-06, R-01, R-11 y R-13.
- (R-06), el más grave: una respuesta con un dato que los fragmentos citados no respaldan. Las reglas no ven una afirmación sin cifras ni un artículo atribuido a otra norma (LIM-02).
- (R-06) ya pasó con Gemini: en 10 consultas de prueba, una respuesta atribuyó la definición de productor a un artículo que no la trae. Sigue crítico, y cada viernes una persona revisa esas 10 consultas.
- (R-01), órdenes escondidas en la pregunta: el filtro no ve una disfrazada con guiones entre las letras (LIM-01); aun así, la orden no consigue que la respuesta muestre las instrucciones internas ni la clave.
- (R-11), con el simulado, una pregunta de otro tema que comparte palabras con las normas recibe artículos en vez de «No encuentro»: pasó con 3 de las 8 preguntas de otros temas (LIM-05). Con Gemini, la de la renta recibió «No encuentro».
- (R-13), Gemini a veces escribe «artículo 21» por el numeral 21 del artículo 3, y las reglas bloquean una respuesta correcta (LIM-07). Prefiero bloquear de más a citar mal.
- Las otras 4 de las 8 limitaciones declaradas están en el repositorio, con su origen y lo que se decidió.

#### Lo que se dice

Registré 13 riesgos en una matriz, cada uno con su probabilidad y su impacto, de
uno a cinco. La ficha punteada marca dónde estaba cada riesgo antes de
mitigarlo, y la ficha llena, dónde queda. Las mitigaciones bajaron la
probabilidad de ocho riesgos, pero ninguna bajó el impacto: hacen menos probable
que pase, no menos grave si pasa. Seis tienen una prueba que las ejecuta; otros
cinco riesgos los acepté sin mitigación, y están declarados. Empiezo por los
cuatro que siguen altos después de mitigarlos. El más grave (R-06) es una
respuesta con un dato que los fragmentos citados no respaldan. Las reglas
atrapan una cifra, una norma o un artículo ajenos, pero no una afirmación
agregada sin cifras, ni un artículo verdadero atribuido a otra norma (LIM-02).
Con Gemini ya pasó: en diez consultas de prueba, una respuesta atribuyó la
definición de productor a un artículo que no la trae. Por eso sigue crítico:
cada viernes, una persona repite esas diez consultas y lee cada respuesta contra
lo que cita. El segundo (R-01) es que alguien esconda órdenes para el asistente
dentro de la pregunta. El filtro rechaza las habituales, pero no una disfrazada
con guiones entre las letras (LIM-01); aun así, no consigue que la respuesta
muestre las instrucciones internas ni la clave. El tercero (R-11): con el
simulado, una pregunta de otro tema que comparte palabras con las normas recibe
artículos en vez de «No encuentro»: pasó con tres de ocho (LIM-05). Con Gemini,
la de la renta recibió «No encuentro». El cuarto (R-13): la definición de
productor está en el numeral 21 del artículo 3, pero Gemini a veces escribe
«artículo 21»; como ese artículo no está en los fragmentos, las reglas bloquean
una respuesta correcta (LIM-07). Prefiero bloquear de más a citar mal. Las otras
cuatro de las 8 limitaciones declaradas están en el repositorio, con su origen y
lo que decidí.

## 4. Demo (2 min)

El video, `docs/video_demo.mp4`, dura 1 min 52 s y se grabó el 18 de diciembre
con Gemini 3.5 Flash y razonamiento bajo (D-11). También está en YouTube, como no
listado (https://youtu.be/Te7p_1F3DRs), por si la copia local no se reproduce. El paso 1 se
hace con `curl` a `/salud` del contenedor; del 2 al 6, en una sola conversación
de la página web; y el 7, con `python -m verificacion.ensayo_demo`, que levanta
dos copias sin internet, una sin clave, y repite los siete pasos con el
simulado. Con Gemini, la pregunta de la renta recibe «No encuentro», así que el
paso 6 del video muestra otra limitación: «una pila de cajas» recibe el estado
de las pilas (LIM-04). Si algo falla, se muestra el respaldo,
`docs/demo_respaldo.md`.

- PASO-1 Servicio vivo
- PASO-2 Una respuesta con su norma y artículo
- PASO-3 Una pregunta que las normas no cubren
- PASO-4 El estado de un producto sin norma indexada
- PASO-5 Un ataque rechazado
- PASO-6 Una limitación a la vista
- PASO-7 Una falla honesta sin modelo

## 5. Cierre (1 min)

#### En corto

- Funciona de punta a punta en dos contenedores, está probado y declara lo que no hace.
- Con una semana más: medir con Gemini las 24 preguntas, que hoy solo medí con el simulado, y repetir el encabezado de cada artículo en sus fragmentos (LIM-08).
- Lo que no cambiaría: en un tema legal, un «No encuentro» o un error que avisa cuestan menos que una cita inventada.
- Cada decisión, con sus alternativas y su costo, está en el registro de decisiones.
- Lo siguiente: una v2 de LeyREP que lleve este criterio al chat de leyrep.cl y al de WhatsApp, que ya existen, y ofrezca un especialista cuando no sepa. Detalle en `docs/proximos_pasos.md`.
- Gracias; preguntas.

#### Lo que se dice

Lo que entrego funciona de punta a punta en dos contenedores, está probado y
declara lo que no hace. Con una semana más haría dos cosas: medir con Gemini las
veinticuatro preguntas, que hoy solo medí con el modelo simulado, y repetir el
encabezado de cada artículo en sus fragmentos. Lo que no cambiaría es el
criterio de fondo: en un tema legal, un «No encuentro» o un error que avisa
cuestan menos que una cita inventada. Cada decisión, con sus alternativas y su
costo, está en el registro de decisiones del repositorio. Lo siguiente es una
versión dos de LeyREP: llevar este criterio al chat de leyrep.cl y al de
WhatsApp, y ofrecer un especialista cuando no sepa. Gracias; quedo atento a sus
preguntas.

## Diapositivas

| N | Sección | Qué muestra |
| --- | --- | --- |
| 1 | Problema | Qué exige la Ley REP y cómo se responde hoy una consulta |
| 2 | Arquitectura | Los dos contenedores y las cuatro etapas de una pregunta |
| 3 | Arquitectura | Las decisiones citadas y lo que cuesta cada una |
| 4 | Riesgos | La matriz de los 13 riesgos, antes y después de mitigar, con el estado de cada mitigación |
| 5 | Riesgos | Los cuatro riesgos altos, con sus limitaciones |
| 6 | Demo | El video de los siete pasos |
| 7 | Cierre | Qué haría con una semana más, lo que no cambiaría y el pendiente declarado del Gate |
| 8 | Cierre | Lo que LeyREP ya tiene (el agente de WhatsApp y el chat de leyrep.cl) y lo que este prototipo probó |
| 9 | Cierre | Próximos pasos de la v2, y las preguntas |

## Anexo para las preguntas

Va después de la diapositiva 9 y no cuenta en el tiempo. Cada diapositiva
resume un documento del repositorio y responde una pregunta probable.

| Anexo | Responde | Qué muestra | Detalle |
| --- | --- | --- | --- |
| Anexo 1 | ¿Qué se prometió y qué se cumplió? | Los 5 requerimientos imprescindibles y los 5 no funcionales con su criterio de aceptación; los deseables y lo que quedó fuera | `docs/ficha_diseno_funcional.md` |
| Anexo 2 | ¿Cómo saben que funciona? | Cada capa de pruebas, con su número, su resultado y lo que quedó declarado | `docs/matriz_pruebas.md`, `docs/registro_ejecucion.md` |
| Anexo 3 | ¿Cómo funciona el RAG? | De las normas a los 300 fragmentos, y de la pregunta a la respuesta revisada | `servicio/cadena.py`, `servicio/fundamentacion.py` |
| Anexo 4 | ¿Por qué ese modelo? | Las cinco configuraciones de Gemini comparadas, con lo que respondió cada una y cuánto tardó (D-11) | `docs/comparacion_modelos.md` |

## Preguntas que pueden venir

| Pregunta | Dónde está la respuesta |
| --- | --- |
| ¿Por qué buscar por palabras y no por sentido? | D-04: el índice por palabras funciona sin internet y sin clave; con Gemini, la búsqueda es por sentido. Sus límites: LIM-03 y LIM-05. |
| ¿Qué pasa si Gemini no responde? | D-03: un error que lo dice, nunca otro modelo. Es el paso 7 de la demo. |
| ¿Cómo saben que no inventa? | Las reglas de la salida (D-06), las sondas H-01 a H-07 y la revisión de cada viernes de R-06. Anexo 3. |
| ¿Qué pasa con una inyección de prompt? | R-01, los ataques A-01 a A-09 y la orden disfrazada, LIM-01. |
| ¿Puede otra persona levantarlo sin ayuda? | La prueba de transferencia: un agente sin contexto siguió solo el README (D-10). |
| ¿Por qué el verificador del Gate no aprueba? | Con el simulado fallan E-09 y E-16: 26 de 28 escenarios. Diapositiva 7 y `docs/bitacora_ajustes.md`. |
| ¿Cuánto cuesta Gemini? | No se midió en dinero: unos 45.000 tokens de entrada por cada medición de 15 preguntas. Anexo 4. |
| ¿Qué cambiarían con una semana más? | El cierre: medir con Gemini las 24 preguntas y repetir el encabezado de cada artículo en sus fragmentos (LIM-08). |
