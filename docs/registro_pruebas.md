# Registro de pruebas de la API

Fecha: 2026-12-10
Servicio probado: http://127.0.0.1:8011 (cliente: httpx2)
Resultado: 20 de 20 casos cumplidos

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | CA-01 y CA-02: consulta con respuesta en la Ley 20.920 | `POST /consultas {"pregunta": "¿Qué es un productor de un...` | 200 | 200 | PASA |
| V-02 | CA-03: consulta con respuesta en el DS 12/2020 | `POST /consultas {"pregunta": "¿Qué es un envase domicili...` | 200 | 200 | PASA |
| V-03 | CA-04: consulta que las normas no cubren | `POST /consultas {"pregunta": "¿Cuál es el sueldo mínimo ...` | 200 | 200 | PASA |
| V-04 | CA-05: estado de un producto del registro | `GET /estado/aceites-lubricantes` | 200 | 200 | PASA |
| V-05 | consulta sobre un producto del registro de estado | `POST /consultas {"pregunta": "¿Qué metas tienen las bate...` | 200 | 200 | PASA |
| V-06 | pregunta con espacios sobrantes, que se recortan | `POST /consultas {"pregunta": "   ¿Qué es un envase domic...` | 200 | 200 | PASA |
| V-07 | comprobación de salud | `GET /salud` | 200 | 200 | PASA |
| V-08 | CA-03: consulta con respuesta en el DS 8/2019 | `POST /consultas {"pregunta": "¿Qué metas de recolección ...` | 200 | 200 | PASA |
| I-01 | falta el campo pregunta | `POST /consultas {}` | 422 | 422 | PASA |
| I-02 | pregunta vacía | `POST /consultas {"pregunta": ""}` | 422 | 422 | PASA |
| I-03 | pregunta solo con espacios | `POST /consultas {"pregunta": "   "}` | 422 | 422 | PASA |
| I-04 | pregunta de 501 caracteres | `POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaa...` | 422 | 422 | PASA |
| I-05 | pregunta con tipo incorrecto | `POST /consultas {"pregunta": 123}` | 422 | 422 | PASA |
| I-06 | cuerpo que no es JSON válido | `POST /consultas {"pregunta": ` | 422 | 422 | PASA |
| I-07 | campo que el contrato no admite | `POST /consultas {"pregunta": "¿Qué es un productor de un...` | 422 | 422 | PASA |
| I-08 | identificador de producto mal formado | `GET /estado/ABC` | 422 | 422 | PASA |
| I-09 | CA-05: producto que no está en el registro | `GET /estado/producto-inexistente` | 404 | 404 | PASA |
| I-10 | método no permitido en consultas | `GET /consultas` | 405 | 405 | PASA |
| I-11 | método no permitido en estado | `DELETE /estado/textiles` | 405 | 405 | PASA |
| I-12 | ruta que no existe | `GET /ruta-inexistente` | 404 | 404 | PASA |
