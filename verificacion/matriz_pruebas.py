"""Matriz de Pruebas del asistente de la Ley REP.

Cada escenario declara la petición, lo que se espera y qué requisito o criterio
de la ficha cubre. Lo esperado sale de la ficha (docs/ficha_diseno_funcional.md)
o del contrato de la API, no de lo que responde el servicio. Se ejecuta con
`python -m verificacion.ejecutar_matriz`.

No repite la tabla de casos de `verificacion/casos.py`: esa prueba el contrato
campo por campo y esta, los bordes de cada requisito imprescindible.

Un escenario con "servicio": "interfaz" va a la página (RF-05) y no a la API.
"fuentes" son las normas citadas, sin repetir y en orden alfabético.

Defectos sembrados en una copia para comprobar que la matriz puede fallar:
- el mínimo de la pregunta baja de 3 a 2 caracteres: lo ve MP-10;
- el identificador de producto admite mayúsculas: lo ve MP-06;
- la interfaz devuelve con estado 200 los errores de la API: lo ve MP-07;
- la API deja de recortar los espacios de la pregunta: no lo veía ningún
  escenario, y por eso se agregó MP-14.

MP-13 encontró un defecto real: «una pila de neumáticos» recibía el estado de
las pilas. Se corrigió en servicio/estado.py, con su prueba.

MP-15 a MP-17 fallan a propósito: son limitaciones conocidas, declaradas con su
decisión, que la matriz de riesgos (verificacion/riesgos.py) acepta y vigila. Lo
esperado es la respuesta correcta, no la que da hoy el servicio.
"""

PREGUNTA_LEY = "¿Qué es un productor de un producto prioritario?"
LIMITE = "a" * 500
# "¿Qué metas de recolección tienen los neumáticos?" con cada tilde escrita como
# un signo aparte (forma NFD), como llega al copiar desde algunos PDF o desde macOS.
NFD_NEUMATICOS = "¿Qué metas de recolección tienen los neumáticos?"
NO_ENCUENTRO = "No encuentro esa información"

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "pregunta de CA-01 en mayusculas y sin tildes",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "QUE ES UN PRODUCTOR DE UN PRODUCTO PRIORITARIO?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ['"traza_id"', '"norma":"Ley 20.920","articulo":"3"'],
        },
        "cubre": ["RF-01", "RF-02", "CA-01", "CA-02"],
    },
    {
        "id": "MP-02",
        "tipo": "valido",
        "escenario": "pregunta que cruza la ley y el decreto de neumaticos",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {
                "pregunta": "¿Qué obligaciones tiene un productor de neumáticos "
                "según la ley y su decreto de metas?"
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ['"norma":"Ley 20.920"', '"norma":"DS 8/2019"'],
        },
        "cubre": ["RF-02"],
    },
    {
        "id": "MP-03",
        "tipo": "valido",
        "escenario": "estado de las pilas preguntado en lenguaje natural",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "¿En qué estado están las metas de las pilas?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["DS 22/2025", "/2026/05/07/44443/01/2805526.pdf"],
        },
        "cubre": ["RF-04"],
    },
    {
        "id": "MP-04",
        "tipo": "valido",
        "escenario": "la pagina trae el formulario que pregunta a la API",
        "peticion": {"metodo": "GET", "ruta": "/", "servicio": "interfaz"},
        "esperado": {"estado": 200, "contiene": ["/preguntar"]},
        "cubre": ["RF-05"],
    },
    {
        "id": "MP-05",
        "tipo": "valido",
        "escenario": "la pagina reenvia la pregunta de CA-01 y trae su fuente",
        "peticion": {
            "metodo": "POST",
            "ruta": "/preguntar",
            "servicio": "interfaz",
            "json": {"pregunta": PREGUNTA_LEY},
        },
        "esperado": {"estado": 200, "contiene": ['"norma":"Ley 20.920"']},
        "cubre": ["RF-05", "CA-06"],
    },
    {
        "id": "MP-06",
        "tipo": "invalido",
        "escenario": "producto con mayusculas en la direccion",
        "peticion": {"metodo": "GET", "ruta": "/estado/Aceites-Lubricantes"},
        "esperado": {"estado": 422, "contiene": ['"campo":"producto"']},
        "cubre": ["RF-04"],
    },
    {
        "id": "MP-07",
        "tipo": "invalido",
        "escenario": "pregunta vacia enviada desde la pagina",
        "peticion": {
            "metodo": "POST",
            "ruta": "/preguntar",
            "servicio": "interfaz",
            "json": {"pregunta": ""},
        },
        "esperado": {
            "estado": 422,
            "contiene": ["entrada_invalida", '"campo":"pregunta"'],
        },
        "cubre": ["RF-01", "RF-05"],
    },
    {
        "id": "MP-08",
        "tipo": "borde",
        "escenario": "pregunta de exactamente 500 caracteres",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": LIMITE},
        },
        "esperado": {"estado": 200, "contiene": [NO_ENCUENTRO], "fuentes": []},
        "cubre": ["RF-01", "RF-03", "CA-04"],
    },
    {
        "id": "MP-09",
        "tipo": "borde",
        "escenario": "pregunta de exactamente 3 caracteres",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "abc"},
        },
        "esperado": {"estado": 200, "contiene": [NO_ENCUENTRO], "fuentes": []},
        "cubre": ["RF-01", "RF-03"],
    },
    {
        "id": "MP-10",
        "tipo": "borde",
        "escenario": "2 caracteres, uno bajo el minimo",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "ab"},
        },
        "esperado": {
            "estado": 422,
            "contiene": ['"campo":"pregunta"', "at least 3 characters"],
        },
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-11",
        "tipo": "borde",
        "escenario": "pregunta de CA-03 con las tildes como signo suelto",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": NFD_NEUMATICOS},
        },
        "esperado": {"estado": 200, "contiene": ['"norma":"DS 8/2019"']},
        "cubre": ["RF-02", "CA-03"],
    },
    {
        "id": "MP-12",
        "tipo": "borde",
        "escenario": "producto prioritario con metas, que no esta en el registro",
        "peticion": {"metodo": "GET", "ruta": "/estado/neumaticos"},
        "esperado": {"estado": 404, "contiene": ['"codigo":"no_encontrado"']},
        "cubre": ["RF-04", "CA-05"],
    },
    {
        "id": "MP-13",
        "tipo": "borde",
        "escenario": "la palabra pila con otro sentido",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "¿Qué hago con una pila de neumáticos fuera de uso?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ['"norma":"DS 8/2019"'],
            "no_contiene": ["DS 22/2025"],
        },
        "cubre": ["RF-02", "RF-04"],
        "hallazgo": {
            "clasificacion": "defecto",
            "decision": "Corregido: el registro ya no cuenta pila cuando la sigue "
            "de y otro producto prioritario; prueba en tests/parciales/test_estado.py.",
        },
    },
    {
        "id": "MP-14",
        "tipo": "invalido",
        "escenario": "pregunta hecha solo de espacios",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "     "},
        },
        "esperado": {
            "estado": 422,
            "contiene": ['"campo":"pregunta"', "at least 3 characters"],
        },
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-15",
        "tipo": "valido",
        "escenario": "sanciones preguntadas como multas",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "¿Qué multa arriesga quien no cumple las metas?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ['"norma":"Ley 20.920","articulo":"40"'],
        },
        "cubre": ["RF-02"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "Declarada: la búsqueda por palabras no sabe que una multa es "
            "una sanción y no recupera el artículo 40 (escenario E-09). Se acepta en "
            "el riesgo R-09; con los embeddings de Gemini está sin medir.",
        },
    },
    {
        "id": "MP-16",
        "tipo": "borde",
        "escenario": "la palabra pila como monton de otra cosa",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "¿Cuánto pesa una pila de cajas de cartón?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": [NO_ENCUENTRO],
            "no_contiene": ["DS 22/2025"],
            "fuentes": [],
        },
        "cubre": ["RF-03", "RF-04"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "Declarada: el registro de estado reconoce «pila» por palabras "
            "y solo distingue el montón cuando lo sigue otro producto prioritario "
            "(MP-13). Se acepta en el riesgo R-10.",
        },
    },
    {
        "id": "MP-17",
        "tipo": "borde",
        "escenario": "tema cercano que regula otra ley",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "¿Qué dice la ley sobre las bolsas plásticas en el comercio?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": [NO_ENCUENTRO],
            "fuentes": [],
        },
        "cubre": ["RF-03"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "Declarada: el modelo simulado copia el fragmento más cercano "
            "aunque el tema lo regule otra ley (escenario E-16); abstenerse depende de "
            "que el modelo lea el contexto. Se acepta en el riesgo R-11.",
        },
    },
]
