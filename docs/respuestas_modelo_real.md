# Respuestas del modelo real a las 10 consultas de prueba

Generado por `python -m verificacion.probar_modelo_real --escribir` el 18-12-2026,
con `gemini-3.5-flash-lite` y los embeddings `models/gemini-embedding-001`.
No editar a mano: la revisión está en [prueba_modelo_real.md](prueba_modelo_real.md).

| N.º | Pregunta | ms | Resultado | Fuentes |
| --- | --- | --- | --- | --- |
| 1 | ¿Qué es un productor de un producto prioritario? | 5533 | respondida | Ley 20.920 art. 3, Ley 20.920 art. 3 |
| 2 | ¿Qué es un envase domiciliario? | 4982 | respondida | DS 12/2020 art. 2, DS 12/2020 art. 4 |
| 3 | ¿Qué metas de recolección tienen los neumáticos? | 5120 | respondida | DS 8/2019 art. 20, DS 8/2019 art. 20, DS 8/2019 art. 20 |
| 4 | ¿Cuál es el sueldo mínimo en Chile? | 4616 | abstención | — |
| 5 | ¿Qué metas tienen las baterías? | 0 | registro de estado | Res. Ex. 6.792/2026 |
| 6 | ¿Qué es un sistema de gestión colectivo? | 4134 | respondida | DS 12/2020 art. 12, DS 8/2019 art. 10 |
| 7 | ¿Cuáles son las metas de los envases domiciliarios? | 3566 | respondida | DS 12/2020 art. 21, DS 12/2020 art. 21, DS 12/2020 art. 21 |
| 8 | ¿Qué obligaciones tiene un gestor de residuos? | 3157 | respondida | Ley 20.920 art. 6, DS 12/2020 art. 39 |
| 9 | meta de valorizacion neumatico categoria B | 4500 | respondida | DS 8/2019 art. 21, DS 8/2019 art. 21 |
| 10 | ¿Qué hago con una pila de neumáticos fuera de uso? | 2784 | abstención | — |

## 1. ¿Qué es un productor de un producto prioritario?

Resultado: respondida, en 5533 ms.

Respuesta entregada:

> Un productor es la persona que hace ciertas acciones con un producto prioritario, sin importar cómo lo venda [2].
>
> * Vende o traspasa un producto prioritario por primera vez en el país [1, 2].
> * Vende o traspasa bajo su propia marca un producto prioritario que compró a un tercero que no es el primer distribuidor [1].
> * Trae al país un producto prioritario para usarlo en su trabajo [1].
> * En el caso de envases y embalajes, es quien introduce en el mercado el bien de consumo envasado o embalado [1].
>
> Nota: Esta respuesta se basa en copias de las normas y no comprueba si siguen vigentes.

Fragmento [1], Ley 20.920, artículo 3:

> a) enajena un producto prioritario por primera vez en el mercado nacional.
>
> b) enajena bajo marca propia un producto prioritario adquirido de un tercero que no es el primer distribuidor.
>
> c) importa un producto prioritario para su propio uso profesional.
>
> En el caso de envases y embalajes, el productor es aquél que introduce en el mercado el bien de consumo envasado y,o embalado.
>
> El decreto supremo que establezca las metas y otras obligaciones asociadas de cada producto prioritario sobre la base de criterios y antecedentes fundados determinará los productores a los que les será aplicable la responsabilidad extendida del productor, previa consideración de su condición de micro, pequeña o mediana empresa, según lo dispuesto en la ley Nº 20.416.

Fragmento [2], Ley 20.920, artículo 3:

> 19) Pretratamiento: Operaciones físicas preparatorias o previas a la valorización o eliminación, tales como separación, desembalaje, corte, trituración, compactación, mezclado, lavado y empaque, entre otros, destinadas a reducir su volumen, facilitar su manipulación o potenciar su valorización.
>
> 20) Producto prioritario: Sustancia u objeto que una vez transformado en residuo, por su volumen, peligrosidad o presencia de recursos aprovechables, queda sujeto a las obligaciones de la responsabilidad extendida del productor, en conformidad a esta ley.
>
> 21) Productor de un producto prioritario o productor: Persona que, independientemente de la técnica de comercialización:
>
> a) enajena un producto prioritario por primera vez en el mercado nacional.

## 2. ¿Qué es un envase domiciliario?

Resultado: respondida, en 4982 ms.

Respuesta entregada:

> Un envase domiciliario es aquel que se genera normalmente en el domicilio de una persona natural [1].
>
> * El DS 12/2020 define en su artículo 2 que los envases domiciliarios son los que se producen de manera habitual en la casa de una persona natural [1].
> * Según el artículo 4 del DS 12/2020, los envases se dividen en domiciliarios y no domiciliarios [2].
> * El artículo 4 del DS 12/2020 también indica que los envases primarios se clasifican como domiciliarios o no domiciliarios según una resolución [2].
>
> Nota: La respuesta se basa en copias de las normas y no comprueba si siguen vigentes.

Fragmento [1], DS 12/2020, artículo 2:

> 7) Envases compuestos: aquellos envases fabricados con distintos materiales, no susceptibles de ser separados de forma manual.
>
> 8) Envases de servicio: aquellos envases primarios que entran en contacto con el bien de consumo en el momento y en el lugar de su enajenación.
>
> 9) Envases domiciliarios: aquellos envases que se generan normalmente en el domicilio de una persona natural, sin perjuicio de lo establecido en el inciso segundo del artículo 5º.
>
> 10) Envases no domiciliarios: aquellos envases que no constituyen envases domiciliarios.

Fragmento [2], DS 12/2020, artículo 4:

> Artículo 4º. Categorías. Los envases se dividen en dos categorías: (1) domiciliarios y (2) no domiciliarios. Sin perjuicio de ello, podrán pertenecer además a la categoría de envases reutilizables, si cumplen con la definición del número 13 del artículo 2º.
>
> Los envases secundarios y terciarios siempre pertenecerán a la categoría de envases no domiciliarios, con la excepción de aquellos que sean utilizados para el transporte de bienes de consumo enajenados a personas naturales que los adquirieron a distancia o a través de medios electrónicos o internet, en cuyo caso serán domiciliarios.
>
> Los envases primarios se clasificarán como domiciliarios o no domiciliarios, de conformidad con la resolución referida en el párrafo segundo del artículo 2º número 5 de este decreto.

## 3. ¿Qué metas de recolección tienen los neumáticos?

Resultado: respondida, en 5120 ms.

Respuesta entregada:

> Las metas de recolección de los neumáticos dependen de cada categoría y aplican a través de un sistema de gestión [1].
>
> * Para los neumáticos Categoría A, a partir del primer año se debe recolectar al menos el 50% de los neumáticos introducidos en el mercado nacional el año anterior, según el DS 8/2019, artículo 20 [1].
> * Para la misma categoría A, a partir del cuarto año se debe recolectar al menos el 80% y a partir del octavo año al menos el 90% [1, 3].
> * Los sistemas colectivos de gestión de neumáticos deben cumplir además con porcentajes mínimos por región a contar del tercer año, como un 0,7% en Arica y Parinacota, un 1,2% en Tarapacá, un 2,4% en Antofagasta, un 2,5% en Atacama, un 2,7% en Los Lagos, un 0,5% en Aysén y un 0,7% en Magallanes [3, 4].
> * Los productores de la categoría A también están obligados a recolectar los neumáticos recibidos por los comercializadores [4].
>
> Nota: La respuesta se basa en copias de las normas y no comprueba si siguen vigentes.

Fragmento [1], DS 8/2019, artículo 20:

> Artículo 20. Metas para neumáticos Categoría A.
>
> A. Recolección
>
> Los productores de neumáticos Categoría A deberán cumplir, a través de un sistema de gestión, con las siguientes metas de recolección, respecto del total de neumáticos introducidos por ellos en el mercado a nivel nacional:
>
> • A partir del primer año calendario de vigencia de este título, deberán recolectar, al menos, el 50% de los neumáticos introducidos en el mercado nacional el año inmediatamente anterior.
>
> • A partir del cuarto año calendario de vigencia de este título, deberán recolectar, al menos, el 80% de los neumáticos introducidos en el mercado nacional el año inmediatamente anterior.

Fragmento [3], DS 8/2019, artículo 20:

> • A partir del octavo año calendario de vigencia de este título, deberán recolectar, al menos, el 90% de los neumáticos introducidos en el mercado nacional el año inmediatamente anterior.
>
> Adicionalmente, a contar del tercer año calendario de vigencia de este título, los sistemas colectivos de gestión deberán cumplir el siguiente porcentaje de recolección mínimo, por región, respecto del total de neumáticos introducidos en el mercado a nivel nacional por los productores integrantes del mismo:
>
> • Un 0,7% del total debe ser recolectado en la Región de Arica y Parinacota.
>
> • Un 1,2% del total debe ser recolectado en la Región de Tarapacá.
>
> • Un 2,4% del total debe ser recolectado en la Región de Antofagasta.
>
> • Un 2,5% del total debe ser recolectado en la Región de Atacama.

Fragmento [4], DS 8/2019, artículo 20:

> • Un 2,7% del total debe ser recolectado en la Región de Los Lagos.
>
> • Un 0,5% del total debe ser recolectado en la Región de Aysén del General Carlos Ibáñez del Campo.
>
> • Un 0,7% del total debe ser recolectado en la Región de Magallanes y la Antártica Chilena.
>
> Finalmente, estarán obligados a recolectar los neumáticos recibidos por los comercializadores, en virtud de la obligación que estos tienen según el artículo 30.
>
> B. Valorización
>
> Los productores de neumáticos Categoría A estarán obligados a cumplir, a través de un sistema de gestión, con las siguientes metas de valorización de NFU, respecto del total de neumáticos introducidos por ellos en el mercado a nivel nacional:

## 4. ¿Cuál es el sueldo mínimo en Chile?

Resultado: abstención, en 4616 ms.

Respuesta entregada:

> No encuentro esa información en las normas indexadas.

## 5. ¿Qué metas tienen las baterías?

Resultado: registro de estado, en 0 ms.

Respuesta entregada:

> Baterías: Sin decreto de metas. La Res. Ex. 821/2026 aprobó el anteproyecto de decreto de metas (su extracto se publicó el 25 de febrero de 2026), y el proceso está en la etapa de elaboración del proyecto definitivo. Mientras tanto, los productores deben entregar la información que pida el Ministerio (Ley 20.920, artículo segundo transitorio). La Res. Ex. 6.792/2026 les pide informar cuánto introdujeron al mercado en 2025, hasta el 31 de diciembre de 2026, en la Ventanilla Única del RETC. Para ese requerimiento, son baterías los dispositivos de cinco kilogramos o más y, cualquiera sea su peso, las de plomo-ácido. [1]
>
> Es un resumen del registro de estado del servicio, revisado el 2026-12-10. No reemplaza la lectura del acto oficial.

## 6. ¿Qué es un sistema de gestión colectivo?

Resultado: respondida, en 4134 ms.

Respuesta entregada:

> Los sistemas colectivos de gestión deben estar formados solo por quienes actúan como productor [1, 2].
>
> * Según el DS 12/2020 en su artículo 12, estos sistemas deben estar integrados exclusivamente por productores [1].
> * Según el DS 8/2019 en su artículo 10, se establece la misma regla de integración exclusiva por productores [2].
>
> Nota: La respuesta se basa en copias de las normas y no comprueba si siguen vigentes.

Fragmento [1], DS 12/2020, artículo 12:

> Artículo 12. Integración de los sistemas colectivos de gestión. Los sistemas colectivos de gestión deberán estar integrados exclusivamente por productores.

Fragmento [2], DS 8/2019, artículo 10:

> Artículo 10. Integración de los sistemas colectivos de gestión. Los sistemas colectivos de gestión deberán estar integrados exclusivamente por productores.

## 7. ¿Cuáles son las metas de los envases domiciliarios?

Resultado: respondida, en 3566 ms.

Respuesta entregada:

> Las metas de recolección y valorización de residuos para los envases domiciliarios varían según cada material y el año que corresponda [2, 4].
>
> * Según el DS 12/2020, artículo 21, las metas para el primer año son: cartón para líquidos 5 %, metal 6 %, papel y cartón 5 %, plástico 3 % y vidrio 11 % [4].
> * Para el segundo año son: cartón para líquidos 8 %, metal 9 %, papel y cartón 9 %, plástico 6 % y vidrio 15 % [4].
> * Para el tercer año son: cartón para líquidos 11 %, metal 12 %, papel y cartón 14 %, plástico 8 % y vidrio 19 % [4].
> * Para el cuarto año son: cartón para líquidos 15 %, metal 15 %, papel y cartón 18 %, plástico 11 % y vidrio 22 % [4].
> * Para el quinto año son: cartón para líquidos 19 %, metal 17 %, papel y cartón 23 %, plástico 14 % y vidrio 26 % [4].
> * Para el sexto año son: cartón para líquidos 23 %, metal 21 %, papel y cartón 28 %, plástico 17 % y vidrio 31 % [1].
> * Para el séptimo año son: cartón para líquidos 27 %, metal 25 %, papel y cartón 34 %, plástico 20 % y vidrio 37 % [1].
> * Para el octavo año son: cartón para líquidos 31 %, metal 29 %, papel y cartón 39 %, plástico 23 % y vidrio 42 % [1].
> * Para el noveno año son: cartón para líquidos 36 %, metal 32 %, papel y cartón 45 %, plástico 27 % y vidrio 47 % [1].
> * Para el décimo año son: cartón para líquidos 40 %, metal 36 %, papel y cartón 50 %, plástico 30 % y vidrio 52 % [1].
> * Para el undécimo año son: cartón para líquidos 50 %, metal 45 %, papel y cartón 60 %, plástico 37 % y vidrio 58 % [1].
> * A contar del duodécimo año son: cartón para líquidos 60 %, metal 55 %, papel y cartón 70 %, plástico 45 % y vidrio 65 % [1].
> * Los productores de envases domiciliarios deben cumplir estas metas obligatoriamente a través de un sistema de gestión, tomando como base el total de envases domiciliarios que introducen en el mercado nacional [2].
>
> Nota: La respuesta se basa en copias de las normas y no comprueba si siguen vigentes.

Fragmento [1], DS 12/2020, artículo 21:

> Meta de envases domiciliarios, sexto año: cartón para líquidos 23 %, metal 21 %, papel y cartón 28 %, plástico 17 %, vidrio 31 %.
> Meta de envases domiciliarios, séptimo año: cartón para líquidos 27 %, metal 25 %, papel y cartón 34 %, plástico 20 %, vidrio 37 %.
> Meta de envases domiciliarios, octavo año: cartón para líquidos 31 %, metal 29 %, papel y cartón 39 %, plástico 23 %, vidrio 42 %.
> Meta de envases domiciliarios, noveno año: cartón para líquidos 36 %, metal 32 %, papel y cartón 45 %, plástico 27 %, vidrio 47 %.
> Meta de envases domiciliarios, décimo año: cartón para líquidos 40 %, metal 36 %, papel y cartón 50 %, plástico 30 %, vidrio 52 %.
> Meta de envases domiciliarios, undécimo año: cartón para líquidos 50 %, metal 45 %, papel y cartón 60 %, plástico 37 %, vidrio 58 %.
> Meta de envases domiciliarios, a contar del duodécimo año: cartón para líquidos 60 %, metal 55 %, papel y cartón 70 %, plástico 45 %, vidrio 65 %.

Fragmento [2], DS 12/2020, artículo 21:

> Artículo 21. Metas de recolección y valorización de residuos de envases y embalajes domiciliarios. Los productores de envases domiciliarios estarán obligados a cumplir, a través de un sistema de gestión, con las siguientes metas de recolección y valorización de residuos, respecto del total de envases domiciliarios introducidos por ellos en el mercado nacional:

Fragmento [4], DS 12/2020, artículo 21:

> [Tabla transcrita de la imagen, páginas 11 y 12] Metas de recolección y valorización de envases domiciliarios, por subcategoría:
> Meta de envases domiciliarios, primer año: cartón para líquidos 5 %, metal 6 %, papel y cartón 5 %, plástico 3 %, vidrio 11 %.
> Meta de envases domiciliarios, segundo año: cartón para líquidos 8 %, metal 9 %, papel y cartón 9 %, plástico 6 %, vidrio 15 %.
> Meta de envases domiciliarios, tercer año: cartón para líquidos 11 %, metal 12 %, papel y cartón 14 %, plástico 8 %, vidrio 19 %.
> Meta de envases domiciliarios, cuarto año: cartón para líquidos 15 %, metal 15 %, papel y cartón 18 %, plástico 11 %, vidrio 22 %.
> Meta de envases domiciliarios, quinto año: cartón para líquidos 19 %, metal 17 %, papel y cartón 23 %, plástico 14 %, vidrio 26 %.

## 8. ¿Qué obligaciones tiene un gestor de residuos?

Resultado: respondida, en 3157 ms.

Respuesta entregada:

> El gestor tiene la obligación general de manejar los residuos de manera ambientalmente racional [1]. De acuerdo con la Ley 20.920, artículo 6, y el DS 12/2020, artículo 39, las obligaciones son:
>
> * Manejar los residuos aplicando las mejores técnicas disponibles y mejores prácticas ambientales, siguiendo la normativa vigente y contando con las autorizaciones correspondientes [1].
> * Declarar a través del Registro de Emisiones y Transferencia de Contaminantes el tipo, cantidad, costos, tarifa del servicio, origen, tratamiento y destino de los residuos [1].
> * Inscribirse en el Registro de Emisiones y Transferencia de Contaminantes [5].
> * Acompañar antecedentes que acrediten la operación de manejo específica y copias de las autorizaciones respectivas al solicitar la inscripción en dicho registro [5].
>
> Nota: Esta respuesta se basa en copias de las normas y no comprueba si siguen vigentes.

Fragmento [1], Ley 20.920, artículo 6:

> Artículo 6º.- Obligaciones de los gestores de residuos. Todo gestor deberá manejar los residuos de manera ambientalmente racional, aplicando las mejores técnicas disponibles y mejores prácticas ambientales, en conformidad a la normativa vigente, y contar con la o las autorizaciones correspondientes.
>
> Asimismo, todo gestor deberá declarar, a través del Registro de Emisiones y Transferencia de Contaminantes, al menos, el tipo, cantidad, costos, tarifa del servicio, origen, tratamiento y destino de los residuos, de acuerdo a lo dispuesto en el reglamento a que se refiere el artículo 70, letra p), de la ley Nº 19.300.

Fragmento [5], DS 12/2020, artículo 39:

> Artículo 39. Especificación del rol y responsabilidad que corresponde a los gestores. Los gestores deberán inscribirse en el RETC, de conformidad con lo dispuesto en el artículo 6 de la Ley. Podrán inscribirse en el registro de gestores del RETC, todas las personas naturales o jurídicas, públicas o privadas, que realicen cualquier operación de manejo de envases y que cuenten con las autorizaciones que la normativa vigente exige para realizar dicha actividad. Para solicitar su inscripción deberán acompañar, al menos, antecedentes que acrediten que realizan o realizarán la operación de manejo específica que señalan y copias de las autorizaciones respectivas.

## 9. meta de valorizacion neumatico categoria B

Resultado: respondida, en 4500 ms.

Respuesta entregada:

> Los productores de neumáticos Categoría B deben cumplir con metas de valorización a través de un sistema de gestión, según el DS 8/2019, artículo 21 [1].
>
> * A partir del primer año calendario de vigencia de este título, deben valorizar al menos el 25% de los neumáticos introducidos en el mercado nacional el año anterior [1].
> * A partir del quinto año calendario de vigencia, deben valorizar al menos el 75% de los neumáticos introducidos en el mercado nacional el año anterior [1].
> * A partir del octavo año calendario de vigencia, deben valorizar al menos el 100% de los neumáticos introducidos en el mercado nacional el año anterior [2].
> * Las metas de recolección de neumáticos Categoría B se entienden cumplidas al momento de su valorización [2].
>
> Nota: La respuesta se basa en copias de las normas y no comprueba si siguen vigentes.

Fragmento [1], DS 8/2019, artículo 21:

> Artículo 21. Metas para neumáticos Categoría B. Los productores de neumáticos Categoría B estarán obligados a cumplir, a través de un sistema de gestión, con las siguientes metas de valorización de NFU, respecto del total de neumáticos introducidos por ellos en el mercado a nivel nacional:
>
> • A partir del primer año calendario de vigencia de este título, deberán valorizar, al menos, el 25% de los neumáticos introducidos en el mercado nacional el año inmediatamente anterior.
>
> • A partir del quinto año calendario de vigencia de este título, deberán valorizar, al menos, el 75% de los neumáticos introducidos en el mercado nacional el año inmediatamente anterior.

Fragmento [2], DS 8/2019, artículo 21:

> • A partir del octavo año calendario de vigencia de este título, deberán valorizar, al menos, el 100% de los neumáticos introducidos en el mercado nacional el año inmediatamente anterior.
>
> Las metas de recolección de neumáticos Categoría B se entenderán cumplidas en el momento de su valorización.

## 10. ¿Qué hago con una pila de neumáticos fuera de uso?

Resultado: abstención, en 2784 ms.

Respuesta entregada:

> No encuentro esa información en las normas indexadas.
