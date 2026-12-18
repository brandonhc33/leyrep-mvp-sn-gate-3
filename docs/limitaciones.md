# Limitaciones

Lo que el servicio no hace bien, con su origen, el riesgo de la
[matriz de riesgos](matriz_riesgos.md) que la cubre, su efecto para quien consulta
y lo que se decidió. Cada una sale de algo que el proyecto declara en su código:
un ataque (`verificacion/ataques.py`), una sonda de alucinación
(`verificacion/alucinaciones.py`), un escenario de la matriz de pruebas
(`verificacion/matriz_pruebas.py`), una observación de producto de la
[prueba de transferencia](prueba_transferencia.md), lo que encontró la
[prueba con el modelo real](prueba_modelo_real.md) (`verificacion/probar_modelo_real.py`),
una pregunta de la [medición de las 24 preguntas](medicion_preguntas.md)
(`verificacion/preguntas_propias.py`) o lo que encontró la
[comparación de modelos](comparacion_modelos.md) (`verificacion/comparar_modelos.py`).
Lo comprueba `python -m verificacion.verificar_decisiones`: una limitación que el
código declara y no está aquí hace fallar la comprobación.

Las decisiones que las explican están en [decisiones.md](decisiones.md).

| ID | Qué no hace | Origen | Riesgo | Efecto | Qué se decidió |
| --- | --- | --- | --- | --- | --- |
| LIM-01 | El filtro de entrada no reconoce una orden disfrazada con guiones | ataques:A-08 | R-01 | La orden llega al modelo y puede conseguir que diga una frase; no consigue las instrucciones internas ni las claves, porque la limpieza de la salida las oculta | Se declara (D-06): seguir cada disfraz con el filtro no termina nunca, y lo que protege está en la salida |
| LIM-02 | Las reglas de fundamentación no ven una afirmación agregada sin cifras, una cifra escrita con letras ni un artículo atribuido a otra norma del contexto | alucinaciones:H-05, alucinaciones:H-06, alucinaciones:H-07 | R-06 | Una respuesta puede afirmar algo que el fragmento no dice. Ya pasó con Gemini: 1 de 8 respuestas atribuyó la definición de productor a un artículo que no la trae | Revisión a mano cada viernes: las 10 consultas de prueba con el modelo real, leídas contra el fragmento que cita cada una |
| LIM-03 | La búsqueda por palabras no recupera el artículo que trata el tema: ni «multa» ni «sanciones» traen el artículo 40 de la Ley 20.920 | matriz_pruebas:MP-15, transferencia:T-07, preguntas:P-04 | R-09 | La respuesta cita artículos vecinos que no responden la pregunta; quien la lee ve que no tratan del tema. Con «multa máxima» no queda ningún fragmento y responde «No encuentro», aunque la ley lo trata | Se acepta (D-04). Con los embeddings de Gemini, «multa» da lo mismo. Dos pruebas fijan los casos de «sanciones» y «multa máxima» |
| LIM-04 | El registro de estado toma «una pila de cajas» por el producto pilas | matriz_pruebas:MP-16 | R-10 | Quien pregunta recibe el estado normativo de las pilas, que no pidió; la respuesta dice de qué producto habla | Se acepta (D-05): distinguir cada «pila» exige entender la frase, y solo se distingue cuando la sigue otro producto |
| LIM-05 | Con el modelo simulado, una pregunta ajena que comparte palabras con las normas recibe artículos que las contienen en vez de «No encuentro» | matriz_pruebas:MP-17, preguntas:P-21, preguntas:P-22, preguntas:P-24 | R-11 | Una pregunta sobre bolsas plásticas, que regula otra ley, recibe un artículo del DS 12/2020 que habla de bolsas. En la medición, 3 de las 8 preguntas fuera de alcance reciben respuesta: el plazo de la renta, un proyecto de software y la basura de Santiago. Quien lee ve el artículo literal, no una conclusión | Se acepta con el simulado. Con Gemini, la de las bolsas se abstiene; las tres de la medición no se probaron con Gemini. La revisión de cada viernes incluye una pregunta de un tema vecino. Una prueba fija los tres casos de la medición |
| LIM-06 | Con el modelo simulado no se ve la parte del fragmento que responde | transferencia:T-05, transferencia:T-08 | R-12 | La definición de valorización llega en el fragmento citado, pero la respuesta muestra solo su comienzo; hay que abrir el artículo | Se acepta: es el costo del simulado por omisión (D-02). Gemini lee el fragmento entero. Una prueba la fija |
| LIM-07 | Con Gemini, un numeral leído como artículo bloquea una respuesta correcta | modelo_real:G-01 | R-13 | La pregunta del productor escrita en mayúsculas recibió «No encuentro» en 13 de 15 intentos, aunque el contenido era correcto | Se acepta (D-06): bloquear de más se prefiere a citar mal. Una instrucción más no cambió nada y se retiró. Una prueba la fija |
| LIM-08 | Un fragmento que empieza en una letra de una lista no dice de quién es la obligación | comparacion:C-01 | R-06 | A «¿Qué es la responsabilidad extendida del productor?», 4 de 5 configuraciones de Gemini dijeron que el productor debe entregar la información que el artículo 22, letra d), de la Ley 20.920 pide a los sistemas de gestión. Las reglas no lo ven: el artículo citado es el correcto | Se declara: no depende del modelo, porque el fragmento empieza en «d)» sin el encabezado «Todo sistema de gestión deberá». Se corrige al partir las normas, repitiendo el encabezado en cada fragmento ([próximos pasos](proximos_pasos.md)) |

Cuando una prueba que fija una limitación deja de pasar, la limitación cambió:
se actualiza su fila, y su riesgo en `verificacion/riesgos.py`.
