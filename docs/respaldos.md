# Componentes de respaldo

Un respaldo reemplaza a una pieza que todavía no está disponible, para poder
ejecutar el resto de la solución. No demuestra nada sobre la pieza que
reemplaza.

## Inventario de piezas

| Pieza | Estado al 4 de diciembre de 2026 | Respaldo |
| --- | --- | --- |
| Interfaz web y API | Reales | No necesita |
| Normas, índice y registro de estado | Reales | No necesita |
| Modelo simulado y búsqueda por palabras | Simulados a propósito: es el modo por omisión | No necesita |
| Modelo real (Gemini) | Incompleto: el código está escrito y nunca se ejecutó contra Gemini | `ModeloRespaldo` |
| Índice con embeddings de Gemini | Incompleto: no se ha construido, porque usa cuota de la clave | El índice por palabras, que usa `ModeloRespaldo` |

## El respaldo del modelo

| Pieza incompleta | Respaldo | Mismo contrato | Cómo se activa | Cómo se ve | Condición de retiro |
| --- | --- | --- | --- | --- | --- |
| Modelo real (Gemini) | `ModeloRespaldo`, en `servicio/modelos.py` | `generar(prompt)` devuelve un texto que solo cita números del contexto. Lo comprueban las pruebas de contrato de `tests/parciales/test_respaldo.py` | `MODELO=real` y `PERMITIR_RESPALDO=1`, cuando falta `GEMINI_API_KEY` | `/salud` responde `"modelo_activo": "respaldo"` (lo comprueba `tests/test_respaldo_api.py`) y el registro de ejecución lo anota en su tabla de componentes | Las tres pruebas de contrato del modelo real pasan sin omitirse y los 28 escenarios se ejecutaron con `MODELO=real` |

`ModeloRespaldo` hace lo mismo que el modelo simulado: copia el comienzo de
cada fragmento recuperado y lo cita. Cambia el nombre con que se muestra, para
que quede a la vista que se pidió el modelo real y atendió un reemplazo.

## Reglas

- El respaldo nunca se activa solo. Sin `PERMITIR_RESPALDO=1`, pedir el modelo
  real sin clave deja la API en `unhealthy`: `/salud` y las consultas responden
  503 con el motivo.
- Solo el valor `1` lo permite. Cualquier otro valor lo deja apagado.
- Con clave, atiende el modelo real aunque el respaldo esté permitido. El
  respaldo no cubre un error de Gemini durante una consulta: ese error se
  muestra.
- Toda ejecución que use el respaldo lo declara en su registro, en la tabla de
  componentes y en la sección «Qué no se probó».
- El respaldo se retira, o se deja solo para pruebas, cuando se cumple la
  condición de la tabla.

## Comprobado

El 4 de diciembre de 2026, en la composición de contenedores:

| Arranque | `/salud` | Escenarios por la interfaz |
| --- | --- | --- |
| `MODELO=real`, sin permiso | 503, `"modelo_activo": "ninguno"`, con el motivo; la API queda `unhealthy` | 5 de 28: solo los de entrada inválida, que se rechazan antes de llegar al modelo |
| `MODELO=real` y `PERMITIR_RESPALDO=1` | 200, `"modelo_activo": "respaldo"` | 26 de 28, igual que directo a la API |
| Sin variables | 200, `"modelo_activo": "simulado"` | 26 de 28 |

Las pruebas de contrato del modelo real se omiten con su motivo. Para
ejecutarlas hacen falta `GEMINI_API_KEY` y `PROBAR_MODELO_REAL=1`, y usan
cuota de la clave.
