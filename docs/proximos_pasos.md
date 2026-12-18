# Próximos pasos: LeyREP v2

Este prototipo no parte de cero ni termina aquí: LeyREP ya atiende consultas
sobre la ley. Este documento dice qué llevar de lo aprendido a una segunda
versión de esa atención: qué integrar, qué mejorar y qué tener en cuenta. No es
un plan técnico: no elige herramientas ni fechas.

## Lo que existe hoy

LeyREP Agente es el asistente de WhatsApp de LeyREP:

- Guía la conversación con menús y botones, y responde las preguntas
  frecuentes.
- Responde preguntas abiertas con documentos normativos.
- Guarda el historial de cada conversación.
- Deriva cada caso a un especialista del equipo comercial y lo registra como
  contacto.

Además hay un chat en leyrep.cl. Los dos corren sobre Laravel. El proyecto del
agente es privado: aquí se describe solo lo necesario para planificar.

## Lo que este prototipo probó

| Lo que probó | Dónde se ve | Por qué importa en la v2 |
| --- | --- | --- |
| Cada respuesta trae su norma, su artículo y el enlace a la publicación oficial | Paso 2 de la demo; decisión D-01 | Quien lee puede comprobar la respuesta sin creerle al asistente |
| Si las normas no cubren la pregunta, dice «No encuentro» | Paso 3; reglas de D-06 | En un tema legal, una cita inventada cuesta más que no responder |
| Los productos sin decreto de metas se responden desde un registro con fecha y acto oficial | Paso 4; D-05 | Es la pregunta más común sobre productos nuevos, y la respuesta cambia con cada acto |
| Las órdenes escondidas en la pregunta se rechazan antes del modelo | Paso 5; D-06 | Un asistente público recibe intentos de manipularlo |
| Sin modelo, falla a la vista en vez de responder con otro | Paso 7; D-03 | Un error que avisa no engaña a nadie |
| Pruebas, un ensayo de la demo y una matriz de riesgos que cualquiera repite | `python -m verificacion.ensayo_demo` y `docs/matriz_riesgos.md` | Cada cambio se comprueba antes de llegar a quien pregunta |

## Integrar

1. **Un solo asistente para leyrep.cl y WhatsApp**, que responda igual en los
   dos: misma base de normas, mismas reglas y mismas citas.
2. **La cita en cada respuesta**, también en WhatsApp: en un mensaje corto, la
   norma, el artículo y el enlace oficial.
3. **Un camino cuando no sabe.** El «No encuentro» de este prototipo, más la
   derivación que el agente ya tiene: «¿Quieres hablar con un especialista?».
4. **La página de consultas de este prototipo en el sitio**, con la marca de
   leyrep.cl ([diseño](diseno_interfaz.md)).

## Mejorar

1. **Más normas.** El DS 22/2025, de aparatos eléctricos y electrónicos y de
   pilas, ya está publicado y este prototipo no lo tiene indexado. Después, los
   decretos de metas de baterías, aceites lubricantes y textiles, cuando se
   publiquen. Cada norma nueva entra con sus preguntas de prueba.
2. **El registro de estado al día.** Quien publica las noticias en leyrep.cl
   lo revisa cuando sale un acto oficial; cada entrada dice cuándo se leyó.
3. **Medir lo que pasa.** Cuántas preguntas quedan sin respuesta, cuántas se
   derivan y de qué tratan: eso dice qué norma o qué pregunta frecuente sumar
   primero.
4. **Cerrar lo que este prototipo dejó abierto.** Repetir con el modelo real
   los 28 escenarios, entre ellos los dos que hoy fallan con el modelo simulado
   (E-09, la multa, y E-16, las bolsas plásticas), y las 24 preguntas propias.
5. **Partir las normas sin perder de quién es cada obligación.** Cuando un
   artículo es una lista larga, repetir su encabezado en cada fragmento: hoy la
   letra d) del artículo 22 de la ley llega sin decir que obliga a los sistemas
   de gestión, y Gemini se la atribuye al productor (LIM-08). Cambiar de modelo
   no lo corrigió ([comparación de modelos](comparacion_modelos.md)).

## Tener en cuenta

1. **Antes de abrirlo al público**, que solo el sitio y WhatsApp puedan usar el
   servicio, con un límite de consultas por persona (D-07).
2. **Una persona revisa cada semana** una muestra de respuestas contra el
   artículo que citan. Es la revisión de los viernes de la matriz de riesgos
   (R-06), llevada a la atención real.
3. **Datos personales.** WhatsApp y la derivación guardan datos de contacto:
   pedir consentimiento, guardar lo mínimo y decir para qué. Este prototipo no
   guarda las preguntas ni datos de quien pregunta.
4. **Las normas cambian.** Las respuestas salen de una copia de cada norma a
   su fecha de publicación; cuando una norma se modifica o se anula, como pasó
   con el decreto de aceites lubricantes, hay que actualizar la copia y el
   registro, y avisarlo en la respuesta.
5. **El modelo real cuesta y tiene cuotas.** Con más consultas hay que decidir
   cuánto se gasta y qué se responde cuando se acaba la cuota, sin cambiar de
   modelo a escondidas (D-03). Con el plan gratuito solo respondió
   `gemini-3.5-flash-lite`; el modelo de la demo, `gemini-3.5-flash`, necesita
   facturación, y con su propio nivel de razonamiento a veces pasa de los 30 s
   que espera el servicio (D-11).
6. **Lo que no cambiaría:** en un tema legal, un «No encuentro» o un error que
   avisa cuestan menos que una cita inventada.
