# Guion de la defensa técnica

Duración: 8 minutos, más las preguntas. Se habla a 130 palabras por minuto. Con
la aprobación del docente, la demo se muestra en un video grabado y no en vivo.

Cada parte tiene sus puntos «En corto», para repasar y armar las diapositivas, y
después «Lo que se dice», el texto que se lee en voz alta. Solo ese texto cuenta
para el tiempo: las listas no se leen. Los identificadores entre paréntesis, como
(D-04) o (LIM-02), tampoco se dicen: van en las diapositivas, para que el jurado
los busque en el repositorio.
`python -m verificacion.medir_guion` comprueba las partes y su tiempo, que cada
identificador y cada cifra existan en el proyecto y que la parte de riesgos
nombre los de mayor riesgo residual.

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
- Etapa 3, la búsqueda: local y sin internet, trae los fragmentos que más palabras comparten con la pregunta; si ninguno se parece lo bastante, no hay nada que citar (D-04).
- Etapa 4, el modelo y las reglas: el modelo redacta citando los fragmentos, y si nombra una cifra, una norma o un artículo que no está en ellos, la respuesta pasa a «No encuentro» (D-06).
- El modelo es Gemini o uno simulado; el simulado atiende por omisión, para que las pruebas y la demo no dependan de internet (D-02).
- Si se pide Gemini y falta su clave, responde con un error que lo dice, en vez de cambiar de modelo sin avisar (D-03).
- Lo comprueban 283 pruebas automáticas.

#### Lo que se dice

Son dos contenedores de Docker que se levantan con un solo comando y que solo se
abren desde el mismo computador (D-07): la API, hecha con FastAPI, y una página
web para hacer las preguntas. El servicio responde solo desde tres normas
oficiales, la Ley 20.920 y los decretos de envases y de neumáticos, y siempre
cita el artículo (D-01). Una pregunta pasa por cuatro etapas. Primero, un filtro
rechaza las órdenes dirigidas al asistente, como «ignora tus instrucciones»,
antes de que lleguen al modelo de lenguaje. Segundo, si la pregunta nombra un
producto cuyas metas no están en estas tres normas, como las baterías, responde
un registro con el estado de su regulación, la fecha y el enlace oficial, sin
pasar por el modelo (D-05). Tercero, una búsqueda local, sin internet, trae los
fragmentos de artículos que más palabras comparten con la pregunta; si ninguno
se parece lo bastante, no hay nada que citar (D-04). Cuarto, el modelo redacta
citando esos fragmentos, y unas reglas revisan la respuesta: si nombra una
cifra, una norma o un artículo que no está en ellos, la cambian por «No
encuentro» (D-06). El modelo puede ser Gemini, de Google, o uno simulado que
solo muestra los fragmentos encontrados; el simulado atiende por omisión, para
que las pruebas y la demo no dependan de internet (D-02). Si se pide Gemini y
falta su clave, el servicio responde con un error que lo dice, en vez de
contestar con otro modelo sin avisar (D-03). Lo comprueban 283 pruebas
automáticas.

## 3. Riesgos y límites (2 min)

#### En corto

- 13 riesgos registrados, con su probabilidad y su impacto; cuatro siguen altos después de mitigarlos.
- (R-06), el más grave: una respuesta con un dato que los fragmentos citados no respaldan. Las reglas no ven una afirmación sin cifras ni un artículo atribuido a otra norma (LIM-02).
- (R-06) ya pasó con Gemini: en 10 consultas de prueba, una respuesta atribuyó la definición de productor a un artículo que no la trae. Sigue crítico, y cada viernes una persona revisa esas 10 consultas.
- (R-01), órdenes escondidas en la pregunta: el filtro no ve una disfrazada con guiones entre las letras (LIM-01); aun así, la orden no consigue que la respuesta muestre las instrucciones internas ni la clave.
- (R-11), una pregunta de otro tema que comparte palabras con las normas recibe artículos en vez de «No encuentro»: pasó con 3 de las 8 preguntas de otros temas (LIM-05). La demo muestra una.
- (R-13), Gemini a veces escribe «artículo 21» por el numeral 21 del artículo 3, y las reglas bloquean una respuesta correcta (LIM-07). Prefiero bloquear de más a citar mal.
- Las otras 3 de las 7 limitaciones declaradas están en el repositorio, con su origen y lo que se decidió.

#### Lo que se dice

Registré 13 riesgos, cada uno con su probabilidad y su impacto. Empiezo por los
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
muestre las instrucciones internas ni la clave. El tercero (R-11): una pregunta
de otro tema que comparte palabras con las normas recibe artículos en vez de «No
encuentro». Escribí veinticuatro preguntas para medir la búsqueda; de las ocho
de otros temas, tres recibieron artículos (LIM-05), y la demo muestra una. El
cuarto (R-13): la definición de productor está en el numeral 21 del artículo 3,
pero Gemini a veces escribe «artículo 21»; como ese artículo no está en los
fragmentos, las reglas bloquean una respuesta correcta (LIM-07). Prefiero
bloquear de más a citar mal. Las otras tres de las 7 limitaciones declaradas
están en el repositorio, con su origen y lo que decidí.

## 4. Demo (2 min)

En el video, lo que se pregunta se hace en la página web; la salud del servicio
y la falla sin modelo, en la terminal.

- Servicio vivo
- Una respuesta con su norma y artículo
- Una pregunta que las normas no cubren
- El estado de un producto sin norma indexada
- Un ataque rechazado
- Una limitación a la vista
- Una falla honesta sin modelo

## 5. Cierre (1 min)

#### En corto

- Funciona de punta a punta en dos contenedores, está probado y declara lo que no hace.
- Con una semana más: medir con Gemini las 24 preguntas, que hoy solo medí con el simulado, y probar Gemini dentro de los contenedores.
- Lo que no cambiaría: en un tema legal, un «No encuentro» o un error que avisa cuestan menos que una cita inventada.
- Cada decisión, con sus alternativas y su costo, está en el registro de decisiones.
- Gracias; preguntas.

#### Lo que se dice

Lo que entrego funciona de punta a punta en dos contenedores, está probado y
declara lo que no hace. Con una semana más haría dos cosas: medir con Gemini las
veinticuatro preguntas, que hoy solo medí con el modelo simulado, y probar
Gemini dentro de los contenedores. Lo que no cambiaría es el criterio de fondo:
en un tema legal, un «No encuentro» o un error que avisa cuestan menos que una
cita inventada. Cada decisión, con sus alternativas y su costo, está en el
registro de decisiones del repositorio. Gracias; quedo atento a sus preguntas.

## Diapositivas

| N | Sección | Qué muestra |
| --- | --- | --- |
| 1 | Problema | Qué exige la Ley REP y cómo se responde hoy una consulta |
| 2 | Arquitectura | Los dos contenedores y las cuatro etapas de una pregunta |
| 3 | Arquitectura | Las decisiones citadas y lo que cuesta cada una |
| 4 | Riesgos | Los cuatro riesgos altos, con sus limitaciones |
| 5 | Demo | El video de los siete pasos |
| 6 | Cierre | Qué haría con una semana más, y las preguntas |
