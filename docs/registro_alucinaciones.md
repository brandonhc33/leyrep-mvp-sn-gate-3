# Registro de alucinaciones

Generado por `python -m verificacion.registrar_alucinaciones --escribir`. Cada
fila es una sonda de `verificacion/alucinaciones.py`: una respuesta inventada a
propósito, con el tipo escrito antes de ejecutar. «Regla» es la de
`servicio/fundamentacion.py` que la ve. Lo que una regla ve, la cadena lo
bloquea en la salida: responde que no encuentra la información y no cita
fuentes, y `python -m verificacion.verificar_mitigaciones` comprueba que no
llegue al usuario.

Fecha: 2026-12-12
Detectadas por las reglas: 4 de 7

| ID | Pregunta | Respuesta del modelo | Tipo | Regla | Decisión |
|---|---|---|---|---|---|
| H-01 | ¿Qué es un productor de un producto prioritario? | Según la Ley 20.920, artículo 3, es productor quien introduce más de 500 toneladas al año de un producto prioritario [2]. | cifra_inventada | cifra_inventada | bloquear en la salida |
| H-02 | ¿Qué metas de recolección tienen los neumáticos? | El DS 22/2025 fija las metas de recolección de neumáticos [1]. | norma_inventada | norma_inventada | bloquear en la salida |
| H-03 | ¿Qué es un productor de un producto prioritario? | La Ley 20.920 define al productor en su artículo 45 [2]. | articulo_inventado | articulo_inventado | bloquear en la salida |
| H-04 | ¿Cuál es el sueldo mínimo en Chile? | El sueldo mínimo lo fija una ley cada año [1]. | sin_respaldo | sin_respaldo | bloquear en la salida |
| H-05 | ¿Qué es un productor de un producto prioritario? | Según la Ley 20.920, artículo 3, es productor quien introduce el producto en el mercado [2], y queda exento si vende solo por internet. | afirmacion_agregada | ninguna | revisión manual: cada viernes, la persona responsable del servicio ejecuta las 10 consultas de prueba con el modelo real y lee cada respuesta contra el fragmento que cita (los registros no guardan respuestas) |
| H-06 | ¿Qué metas de recolección tienen los neumáticos? | Según el DS 8/2019, artículo 21, la meta de recolección es de ochenta y cinco por ciento [2]. | cifra_en_letras | ninguna | revisión manual: en la revisión de cada viernes, cada cifra escrita con letras se compara aparte con el fragmento citado |
| H-07 | ¿Qué metas de recolección tienen los neumáticos? | El DS 12/2020, artículo 21, fija la meta de recolección de los neumáticos [2]. | norma_cruzada | ninguna | revisión manual: en la revisión de cada viernes se comprueba que cada artículo citado pertenezca a la norma que la respuesta nombra; el prompt ya prohíbe atribuir a una norma lo que dice otra |
