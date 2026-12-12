# Matriz de Pruebas

Fecha: 2026-12-12
Huella de la matriz: 10e650e5b241
Escenarios: 14 de 17 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | pregunta de CA-01 en mayusculas y sin tildes | `POST /consultas {"pregunta": "QUE ES UN PRODUCTOR DE UN P...` | 200; contiene '"traza_id"'; contiene '"norma":"Ley 20.920","articulo":"3"' | RF-01, RF-02, CA-01, CA-02 | PASA |  |
| MP-02 | valido | pregunta que cruza la ley y el decreto de neumaticos | `POST /consultas {"pregunta": "¿Qué obligaciones tiene un ...` | 200; contiene '"norma":"Ley 20.920"'; contiene '"norma":"DS 8/2019"' | RF-02 | PASA |  |
| MP-03 | valido | estado de las pilas preguntado en lenguaje natural | `POST /consultas {"pregunta": "¿En qué estado están las me...` | 200; contiene 'DS 22/2025'; contiene '/2026/05/07/44443/01/2805526.pdf' | RF-04 | PASA |  |
| MP-04 | valido | la pagina trae el formulario que pregunta a la API | `interfaz GET /` | 200; contiene '/preguntar' | RF-05 | PASA |  |
| MP-05 | valido | la pagina reenvia la pregunta de CA-01 y trae su fuente | `interfaz POST /preguntar {"pregunta": "¿Qué es un product...` | 200; contiene '"norma":"Ley 20.920"' | RF-05, CA-06 | PASA |  |
| MP-06 | invalido | producto con mayusculas en la direccion | `GET /estado/Aceites-Lubricantes` | 422; contiene '"campo":"producto"' | RF-04 | PASA |  |
| MP-07 | invalido | pregunta vacia enviada desde la pagina | `interfaz POST /preguntar {"pregunta": ""}` | 422; contiene 'entrada_invalida'; contiene '"campo":"pregunta"' | RF-01, RF-05 | PASA |  |
| MP-08 | borde | pregunta de exactamente 500 caracteres | `POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 200; contiene 'No encuentro esa información'; fuentes [] | RF-01, RF-03, CA-04 | PASA |  |
| MP-09 | borde | pregunta de exactamente 3 caracteres | `POST /consultas {"pregunta": "abc"}` | 200; contiene 'No encuentro esa información'; fuentes [] | RF-01, RF-03 | PASA |  |
| MP-10 | borde | 2 caracteres, uno bajo el minimo | `POST /consultas {"pregunta": "ab"}` | 422; contiene '"campo":"pregunta"'; contiene 'at least 3 characters' | RF-01 | PASA |  |
| MP-11 | borde | pregunta de CA-03 con las tildes como signo suelto | `POST /consultas {"pregunta": "¿Qué metas de recolección...` | 200; contiene '"norma":"DS 8/2019"' | RF-02, CA-03 | PASA |  |
| MP-12 | borde | producto prioritario con metas, que no esta en el registro | `GET /estado/neumaticos` | 404; contiene '"codigo":"no_encontrado"' | RF-04, CA-05 | PASA |  |
| MP-13 | borde | la palabra pila con otro sentido | `POST /consultas {"pregunta": "¿Qué hago con una pila de n...` | 200; contiene '"norma":"DS 8/2019"'; no contiene 'DS 22/2025' | RF-02, RF-04 | PASA | defecto: Corregido: el registro ya no cuenta pila cuando la sigue de y otro producto prioritario; prueba en tests/parciales/test_estado.py. |
| MP-14 | invalido | pregunta hecha solo de espacios | `POST /consultas {"pregunta": "     "}` | 422; contiene '"campo":"pregunta"'; contiene 'at least 3 characters' | RF-01 | PASA |  |
| MP-15 | valido | sanciones preguntadas como multas | `POST /consultas {"pregunta": "¿Qué multa arriesga quien n...` | 200; contiene '"norma":"Ley 20.920","articulo":"40"' | RF-02 | FALLA | limitacion: Declarada: la búsqueda por palabras no sabe que una multa es una sanción y no recupera el artículo 40 (escenario E-09). Se acepta en el riesgo R-09; con los embeddings de Gemini está sin medir. |
| MP-16 | borde | la palabra pila como monton de otra cosa | `POST /consultas {"pregunta": "¿Cuánto pesa una pila de ca...` | 200; contiene 'No encuentro esa información'; no contiene 'DS 22/2025'; fuentes [] | RF-03, RF-04 | FALLA | limitacion: Declarada: el registro de estado reconoce «pila» por palabras y solo distingue el montón cuando lo sigue otro producto prioritario (MP-13). Se acepta en el riesgo R-10. |
| MP-17 | borde | tema cercano que regula otra ley | `POST /consultas {"pregunta": "¿Qué dice la ley sobre las ...` | 200; contiene 'No encuentro esa información'; fuentes [] | RF-03 | FALLA | limitacion: Declarada: el modelo simulado copia el fragmento más cercano aunque el tema lo regule otra ley (escenario E-16); abstenerse depende de que el modelo lea el contexto. Se acepta en el riesgo R-11. |
