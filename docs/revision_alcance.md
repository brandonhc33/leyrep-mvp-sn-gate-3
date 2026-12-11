# Revisión del alcance

Revisor: Brandon Hernández (autorrevisión)
Fecha: 2026-12-10

La ficha se terminó el 4 de diciembre de 2026 y se revisó seis días después,
con la pauta de cinco criterios del bloque 34 y la salida de
`python -m verificacion.resumen_ficha`. Es una autorrevisión: no reemplaza la
mirada de otra persona.

- Hallazgo 1 (criterio 2): RF-04 deja fuera las pilas y los aparatos eléctricos y electrónicos, que tienen decreto de metas propio (DS 22/2025) y que el corpus no indexa. Una pregunta sobre ellos recibe solo artículos generales de la ley, sin aviso de que existe un decreto.
  Decisión: aceptado. Cambio: RF-04 suma pilas y aparatos eléctricos y electrónicos al registro de estado, que avisa del decreto con su enlace y la fecha en que rigen sus metas.
- Hallazgo 2 (criterio 3): la sección 3 dice que por omisión atiende un modelo simulado, pero el diagrama no lo muestra: solo dibuja Gemini.
  Decisión: aceptado. Cambio: el diagrama suma la caja «Modelo simulado» dentro del contenedor del servicio, con la variable MODELO que elige entre los dos.
- Hallazgo 3 (criterio 4): el único caso negativo de RF-03, CA-04, es una pregunta sin ninguna palabra de las normas. No comprueba la abstención ante una pregunta ajena que comparte vocabulario con ellas, que es el caso difícil.
  Decisión: aplazado. Se mide con las preguntas fuera de alcance del conjunto de 24 (CA-11) y, si falla, se declara como limitación.

Acierto: los criterios de aceptación usan preguntas exactas y resultados observables (campos, textos y códigos), y cada RNF dice qué se mide, cuánto y con qué conjunto de prueba.
