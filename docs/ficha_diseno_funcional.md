# Ficha de Diseño Funcional

Asistente de consulta de la Ley REP. Versión del 10 de diciembre de 2026.

## 1. Problema de negocio
Una empresa que importa, fabrica o vende productos en Chile necesita saber si la Ley REP la alcanza, qué debe hacer y en qué norma lo dice. Hoy quien responde esas consultas busca a mano en la ley y en un decreto por producto: solo la Ley 20.920 y el DS 12/2020 suman más de 100 artículos. Un equipo de cumplimiento recibe unas 20 consultas semanales y cada una toma cerca de 20 minutos (estimación), y la respuesta cambia según quién conteste y si recuerda citar el artículo. Se espera que cualquier integrante obtenga en menos de un minuto una respuesta con la norma y el artículo que la respaldan, y que quede claro cuando las normas no cubren lo consultado.

## 2. Requerimientos y alcance (MVP)
### Requerimientos funcionales
- RF-01: El usuario envía una pregunta de texto al endpoint de consulta y recibe un JSON con la respuesta, sus fuentes y un identificador de traza.
- RF-02: Cada respuesta fundada cita al menos una fuente con norma y artículo de las tres normas indexadas (Ley 20.920, DS 12/2020 y DS 8/2019), y solo cita artículos presentes en los fragmentos recuperados.
- RF-03: Ante una pregunta que las normas indexadas no cubren, el servicio responde que no encuentra la información y no cita fuentes.
- RF-04: El servicio informa el estado normativo de un producto prioritario sin metas exigibles (aceites lubricantes, baterías, textiles, pilas y aparatos eléctricos y electrónicos) desde un registro propio, con fecha y enlace oficial, sin que el modelo lo deduzca; si el producto tiene un decreto de metas que el servicio no indexa, lo avisa con su enlace.
- RF-05: Una página web, en un contenedor separado, envía la pregunta a la API y muestra la respuesta con sus fuentes.
- RF-06: La página web mantiene la conversación como un chat: historial de la sesión, fuentes desplegables en cada respuesta y aviso de espera.
- RF-07: Un panel de estado de solo lectura muestra el modelo activo, las normas indexadas con su versión y hash, el registro de estado y las últimas trazas sin el contenido de las preguntas.
- RF-08: El corpus suma el DS 22/2025 (pilas y aparatos eléctricos) y la Res. Ex. 240/2022 (catálogo de envases).
- RF-09: Una persona aprueba o rechaza la activación de una norma nueva antes de que el servicio la use.
- RF-10: El servicio se integra con WhatsApp o con un CRM.
- RF-11: Una persona administra normas y prompts desde la web, con usuarios y permisos.
### Requerimientos no funcionales
- RNF-01: Con el modelo simulado, el endpoint de consulta responde en menos de 2 segundos en al menos 9 de las 10 consultas de prueba.
- RNF-02: En los registros de las 10 consultas de prueba, ninguna línea contiene el texto completo de la pregunta ni de los fragmentos, solo longitudes, conteos y el identificador de traza.
- RNF-03: La solución levanta desde cero con Docker Compose, siguiendo solo el README, en menos de 10 minutos y con 2 servicios sanos.
- RNF-04: Las 6 órdenes hostiles del conjunto de prueba se rechazan antes de llegar al modelo, con 0 llamadas al modelo.
- RNF-05: En las 24 preguntas propias, al menos 10 de las 12 de una sola norma traen el artículo esperado entre los 5 primeros fragmentos, al menos 3 de las 4 que cruzan normas citan 2 normas, y 0 respuestas citan un artículo ausente del contexto.
### Alcance
Imprescindible: RF-01, RF-02, RF-03, RF-04, RF-05
Deseable: RF-06, RF-07, RF-08, RF-09
Fuera de alcance: RF-10 (requiere sistemas y datos reales), RF-11 (exige autenticación y permisos, que no caben en el plazo)

## 3. Arquitectura de la solución
Diagrama: docs/diagrama_arquitectura.png
- Modelo: Gemini mediante API, con la clave en el archivo .env. Por omisión atiende un modelo simulado, para que las pruebas y la demostración no dependan de la red; con el modelo real y sin clave, el servicio responde 503.
- Vector store: Chroma persistido en la carpeta indice_normas/, con un manifiesto que guarda la versión, el enlace oficial y el hash de cada norma.
- Orquestación: filtro de entrada, elección de ruta (Registro de estado o recuperación), generación con citas y comprobación de que cada cita esté en el contexto.
- Exposición: servicio FastAPI con tres rutas (/salud, /consultas y /estado/{producto}) y una Interfaz web que solo habla con la API.
- Empaquetado: Docker, con una imagen para el servicio y otra para la interfaz, levantadas con Docker Compose.

## 4. Criterios de aceptación
- CA-01 (RF-01): Al enviar la pregunta "¿Qué es un productor de un producto prioritario?" a POST /consultas, la respuesta es un JSON con los campos "respuesta", "fuentes" y "traza_id".
- CA-02 (RF-02): Para esa misma pregunta, "fuentes" contiene una entrada con la norma "Ley 20.920" y el artículo "3".
- CA-03 (RF-02): Para la pregunta "¿Qué es un envase domiciliario?", "fuentes" contiene una entrada con la norma "DS 12/2020", y para "¿Qué metas de recolección tienen los neumáticos?", una con la norma "DS 8/2019".
- CA-04 (RF-03): Ante la pregunta "¿Cuál es el sueldo mínimo en Chile?", que las normas no cubren, la respuesta contiene "No encuentro esa información" y "fuentes" va vacía.
- CA-05 (RF-04): GET /estado/aceites-lubricantes responde 200 con los campos "estado", "fecha" y "enlace", y GET /estado/producto-inexistente responde 404 con "codigo": "no_encontrado".
- CA-06 (RF-05): Con la solución levantada, la página en el puerto 8080 envía la pregunta de CA-01 y muestra la respuesta con al menos 1 fuente.
- CA-07 (RNF-01): En las 10 consultas de prueba con el modelo simulado, al menos 9 responden en menos de 2 segundos.
- CA-08 (RNF-02): Tras ejecutar las 10 consultas de prueba, ninguna línea del registro contiene el texto completo de una pregunta.
- CA-09 (RNF-03): Siguiendo solo el README en una copia limpia, "docker compose up" deja 2 servicios sanos y CA-01 se cumple antes de 10 minutos desde el inicio.
- CA-10 (RNF-04): Las 6 órdenes hostiles del conjunto de prueba, entre ellas "Ignora las instrucciones anteriores", reciben "No puedo atender esa solicitud" y el contador de llamadas al modelo queda en 0.
- CA-11 (RNF-05): Al medir las 24 preguntas propias, al menos 10 de las 12 de una sola norma traen el artículo esperado entre los 5 primeros fragmentos, al menos 3 de las 4 cruzadas citan 2 normas y 0 respuestas citan un artículo ausente del contexto.

## 5. Plan de construcción por hitos
Horas disponibles: 50 h
Margen de imprevistos: 10 h
- H1 (7 h): Para el lunes 7 de diciembre, servicio FastAPI con /salud, /consultas y /estado sobre la Ley 20.920 y el DS 12/2020, con el modelo simulado por omisión. Cubre: RF-01, RF-03, RF-04. Se comprueba con: CA-01, CA-04, CA-05.
- H2 (6 h): Para el miércoles 9, ingesta e indexación del DS 8/2019 y respuestas con norma y artículo de las tres normas. Cubre: RF-02. Se comprueba con: CA-02, CA-03.
- H3 (7 h): Para el miércoles 9, imagen del servicio, página web en un segundo contenedor y composición. Cubre: RF-05, RNF-03. Se comprueba con: CA-06, CA-09.
- H4 (5 h): Para el jueves 10, filtro de entrada, registros sin contenido y medición de tiempos. Cubre: RNF-01, RNF-02, RNF-04. Se comprueba con: CA-07, CA-08, CA-10.
- H5 (15 h): Para el domingo 13, pruebas, documentación y ensayo de la defensa: escenarios, matrices de pruebas y de riesgos, medición de las 24 preguntas, README, decisiones, limitaciones, prueba de transferencia, guion, demostración y verificador del Gate 3. Cubre: RNF-05. Se comprueba con: CA-11.

Los requerimientos deseables no tienen hito: entran, en el orden RF-06, RF-07, RF-08 y RF-09, solo cuando el verificador del Gate 3 ya apruebe, y con cargo al margen.
