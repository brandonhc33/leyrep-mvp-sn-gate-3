# Ficha de Diseño Funcional

Asistente de consulta de la Ley REP. Versión del 4 de diciembre de 2026.

## 1. Problema de negocio
Una empresa que importa, fabrica o vende productos en Chile necesita saber si la Ley REP la alcanza, qué debe hacer y en qué norma lo dice. Hoy quien responde esas consultas busca a mano en la ley y en un decreto por producto: solo la Ley 20.920 y el DS 12/2020 suman más de 100 artículos. Un equipo de cumplimiento recibe unas 20 consultas semanales y cada una toma cerca de 20 minutos (estimación), y la respuesta cambia según quién conteste y si recuerda citar el artículo. Se espera que cualquier integrante obtenga en menos de un minuto una respuesta con la norma y el artículo que la respaldan, y que quede claro cuando las normas no cubren lo consultado.

## 2. Requerimientos y alcance (MVP)
### Requerimientos funcionales
- RF-01: El usuario envía una pregunta de texto al endpoint de consulta y recibe un JSON con la respuesta, sus fuentes y un identificador de traza.
- RF-02: Cada respuesta fundada cita al menos una fuente con norma y artículo de las tres normas indexadas (Ley 20.920, DS 12/2020 y DS 8/2019), y solo cita artículos presentes en los fragmentos recuperados.
- RF-03: Ante una pregunta que las normas indexadas no cubren, el servicio responde que no encuentra la información y no cita fuentes.
- RF-04: El servicio informa el estado normativo de un producto prioritario sin metas exigibles (aceites lubricantes, baterías y textiles) desde un registro propio, con fecha y enlace oficial, sin que el modelo lo deduzca.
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
[PENDIENTE: se completa en el Bloque 34]

## 5. Plan de construcción por hitos
[PENDIENTE: se completa en el Bloque 34]
