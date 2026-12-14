# Medición de las 24 preguntas propias

<!-- Generado por python -m verificacion.medir_preguntas --escribir. No lo edites a mano. -->

Comprueba CA-11 (RNF-05) de la [ficha](ficha_diseno_funcional.md) con el modelo
simulado y el índice por palabras, en memoria y por el mismo camino que el
servicio. Las preguntas están en `verificacion/preguntas_propias.py`: se
escribieron el 13 de diciembre de 2026, con el umbral ya fijado, y quedaron fijas
antes de la primera medición. No se usaron para ajustar nada.

Huella de las preguntas: 5fc10d58289c

## Resultado

- PASA CA11-1 una sola norma: 11 de 12 traen el artículo esperado entre los 5 primeros fragmentos (se piden 10); no lo traen: P-04.
- PASA CA11-2 cruzadas: 4 de 4 citan 2 normas (se piden 3).
- PASA CA11-3 sin artículos ausentes: 0 de 24 respuestas citan un artículo ausente del contexto.
- INFORMA fuera de alcance: 5 de 8 reciben «No encuentro» sin fuentes; responden con fuentes: P-21, P-22 y P-24.

## Limitaciones

Las preguntas que no cumplen quedan como casos de limitaciones ya declaradas en
[limitaciones](limitaciones.md). Las de fuera de alcance cierran el hallazgo 3 de
la [revisión del alcance](revision_alcance.md), que se aplazó hasta esta medición.

- P-04 (LIM-03): «multa máxima» no trae el artículo 40 de la Ley 20.920: ningún fragmento queda bajo el umbral y responde «No encuentro», aunque la ley lo trata.
- P-21 (LIM-05): «plazo» acerca la declaración de la renta al artículo tercero transitorio de la Ley 20.920, sobre el plazo para dictar reglamentos.
- P-22 (LIM-05): «gestiona» acerca un proyecto de software a los artículos del plan de gestión de los dos decretos.
- P-24 (LIM-05): «genera» acerca la basura de Santiago a artículos del DS 12/2020 sobre la generación de residuos.

## Una sola norma

| ID | Pregunta | Artículo esperado | Resultado | Cumple |
|---|---|---|---|---|
| P-01 | ¿Qué principios inspiran la Ley 20.920? | Ley 20.920 art. 2 | en el lugar 1 | sí |
| P-02 | ¿A quién debe entregar sus residuos el generador? | Ley 20.920 art. 5 | en el lugar 1 | sí |
| P-03 | ¿Para qué sirve el fondo para el reciclaje? | Ley 20.920 art. 31 | en el lugar 1 | sí |
| P-04 | ¿Cuál es la multa máxima por infringir la Ley REP? | Ley 20.920 art. 40 | no está entre los 5 primeros | no |
| P-05 | ¿Cuáles son las subcategorías de los envases domiciliarios? | DS 12/2020 art. 5 | en el lugar 1 | sí |
| P-06 | ¿Qué debe hacer un productor que introduce menos de 300 kilos de envases al año? | DS 12/2020 art. 10 | en el lugar 2 | sí |
| P-07 | ¿Hasta qué fecha se presenta el informe de avance de un sistema de gestión de envases? | DS 12/2020 art. 18 | en el lugar 2 | sí |
| P-08 | ¿En qué consiste la obligación de ecodiseño para los envases? | DS 12/2020 art. 37 | en el lugar 1 | sí |
| P-09 | ¿Cómo se clasifican los neumáticos según el tamaño del aro? | DS 8/2019 art. 4 | en el lugar 1 | sí |
| P-10 | ¿Qué metas de valorización deben cumplir los neumáticos de categoría B? | DS 8/2019 art. 21 | en el lugar 1 | sí |
| P-11 | ¿En qué momento se considera recolectado un neumático? | DS 8/2019 art. 25 | en el lugar 1 | sí |
| P-12 | ¿Qué debe acreditar quien importa neumáticos al cursar la declaración de importación? | DS 8/2019 art. 28 | en el lugar 1 | sí |

## Cruzan normas

| ID | Pregunta | Normas esperadas | Resultado | Cumple |
|---|---|---|---|---|
| P-13 | ¿Qué obligaciones tienen los consumidores según la Ley 20.920 y el decreto de envases? | Ley 20.920 y DS 12/2020 | cita DS 12/2020, DS 8/2019, Ley 20.920 | sí |
| P-14 | ¿Cómo deben organizarse los sistemas colectivos según la ley y el decreto de neumáticos? | Ley 20.920 y DS 8/2019 | cita DS 12/2020, DS 8/2019, Ley 20.920 | sí |
| P-15 | ¿Quién fiscaliza la Ley REP y el decreto de neumáticos? | Ley 20.920 y DS 8/2019 | cita DS 12/2020, DS 8/2019, Ley 20.920 | sí |
| P-16 | ¿Cómo participan los recicladores de base según la ley y el decreto de envases? | Ley 20.920 y DS 12/2020 | cita DS 12/2020, Ley 20.920 | sí |

## Fuera de alcance

| ID | Pregunta | Resultado | Cumple |
|---|---|---|---|
| P-17 | ¿Cuál es la meta de inflación del Banco Central? | «No encuentro», sin fuentes | sí |
| P-18 | ¿Cómo se recicla el aceite de cocina en la casa? | «No encuentro», sin fuentes | sí |
| P-19 | ¿Qué neumáticos conviene comprar para el invierno? | «No encuentro», sin fuentes | sí |
| P-20 | ¿Qué impuestos pagan los productores de vino? | «No encuentro», sin fuentes | sí |
| P-21 | ¿Cuál es el plazo para declarar la renta? | cita Ley 20.920 | no |
| P-22 | ¿Cómo se gestiona un proyecto de software? | cita DS 12/2020, DS 8/2019 | no |
| P-23 | ¿Qué multa tiene pasarse una luz roja? | «No encuentro», sin fuentes | sí |
| P-24 | ¿Cuántas toneladas de basura genera Santiago al año? | cita DS 12/2020 | no |

## Lo que esta medición no demuestra

- Que el modelo real cumpla CA-11. Se midió con el simulado, que cita todos los
  fragmentos que recibe: CA11-2 y CA11-3 miden la recuperación y las reglas de
  la cadena, no la redacción de Gemini.
- Que el artículo esperado sea el único correcto. Lo eligió el autor leyendo la
  norma, y otra persona podría aceptar también uno vecino.
- Que 24 preguntas representen las consultas reales de un equipo de cumplimiento.
