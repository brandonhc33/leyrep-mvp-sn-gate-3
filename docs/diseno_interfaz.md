# Diseño de la página de consultas

La página de `interfaz/pagina.html` es lo que ve quien pregunta, en
`http://127.0.0.1:8080`. El 17 de diciembre de 2026 se rediseñó con la marca
de LeyREP, y el 18 pasó a ser un chat (RF-06). La ruta `/preguntar` y lo que la
API responde a una consulta sobre las normas no cambiaron. Lo nuevo del
servicio es que un saludo o un pedido de ayuda recibe una presentación fija, sin
modelo ni citas (`servicio/conversacion.py`), en vez de «No encuentro».

RF-06 es un requerimiento deseable, y la [ficha](ficha_diseno_funcional.md)
dice que los deseables entran solo cuando el verificador del Gate 3 aprueba.
Entró antes, a pedido del autor. No cambia lo que se evalúa: los 28 escenarios
de la ejecución consultan la API y no la página.

## Antes y ahora

| | Antes | Ahora |
| --- | --- | --- |
| Forma | Un formulario: cada respuesta reemplazaba la anterior | Un chat: las preguntas y respuestas de la sesión quedan una bajo otra, y «Nueva conversación» las borra. No se guardan: al recargar la página, se pierden |
| Respuesta | Un bloque de texto preformateado | Con Gemini, párrafos y listas redactados. Con el simulado, el artículo más cercano en un recuadro con su norma, los demás en «Ver otros artículos relacionados» y un aviso de que es el modo demostración |
| Citas | Los `[1]` quedaban como texto | Cada `[n]` es un botón: al pasar por encima resalta su fuente, y al pulsarlo abre las fuentes y la muestra |
| Fuentes | Una lista numerada de enlaces | Plegadas bajo cada respuesta, con una etiqueta por norma a la vista («Neumáticos, 1 artículo»). Al abrirlas, cada norma con su enlace oficial y sus artículos, con los números que los citan |
| Resultado | Solo el texto | Un sello con el tipo de resultado, en palabras y en color |
| Para empezar | Una caja vacía con un ejemplo de fondo | Cuatro preguntas de ejemplo, el alcance y un panel con 20 preguntas frecuentes en cinco temas |
| Mientras espera | «Buscando en las normas…» | El mismo aviso, dentro de la respuesta que se está armando, con tres puntos que se mueven |
| Marca | Sin marca; fuente del sistema; verde genérico | El logo de LeyREP, los colores de leyrep.cl, la fuente Atkinson Hyperlegible Next y el anillo del logo de fondo |
| Peso | 5 KB | 133 KB: la fuente y los logos van dentro del archivo |
| Tema oscuro | Sí | No: la marca de leyrep.cl es clara |

## Decisiones

**1. Cada cita lleva a su artículo.** Lo que distingue a este servicio es que
cada respuesta dice de qué artículo sale. Las marcas numeradas en el texto
siguen el estilo más común entre los asistentes que citan
([estudio de nueve sistemas, arXiv 2604.15326](https://arxiv.org/pdf/2604.15326)).
Nielsen Norman Group observa que la gente casi no hace clic en las citas y
recomienda distinguirlas del cuerpo del texto
([IA explicable](https://www.nngroup.com/articles/explainable-ai/)): por eso la
marca tiene otro color y forma que el texto, y bajo cada respuesta se ve qué
normas cita y cuántos artículos aun con las fuentes plegadas. Se pliegan para
que la conversación se pueda leer de corrido, como pide RF-06.

**2. No saber es un resultado, no un error.** El sello de arriba de cada
respuesta distingue cinco casos con color y con palabras: «Con respaldo en la
norma» (verde), «No está en las normas que consulto» (ámbar), «Según el
registro de estado, revisado el…» (ocre), «Solicitud no atendida» (rojo) y «No
se pudo responder» (rojo, con el mensaje de la API y «Volver a intentar»). Tras
un «No encuentro» o un rechazo, la respuesta propone escribir la pregunta de
otra forma o abrir las preguntas frecuentes. La abstención no se ve como una
falla de la página: es la decisión D-01.

**3. Un chat, pero cada pregunta por sí sola.** La página manda cada pregunta
sola a `/preguntar`, sin las anteriores: el servicio no recuerda la
conversación. Por eso bajo la caja dice «Cada pregunta se responde por sí sola:
escríbela completa», para que nadie pregunte «¿y los de categoría A?» esperando
que se entienda por lo anterior. Un saludo, un agradecimiento o «¿qué puedes
hacer?» reciben la presentación fija del servicio, porque en un chat un «No
encuentro» a un «hola» se lee como un error.

**4. Ejemplos y preguntas frecuentes.** Una caja vacía obliga a adivinar qué se
puede preguntar. Las preguntas sugeridas son una práctica habitual en los
asistentes legales para eso
([ejemplo de interfaz legal](https://contra.com/p/ZvvLkFNY-ai-chat-interface-for-legal-professionals)).
Las cuatro de la bienvenida dan los cuatro tipos de respuesta con citas: una
definición de la ley, las metas de envases, las de neumáticos y el estado de un
producto sin decreto. El panel de preguntas frecuentes reúne 20, en cinco
temas, tomadas de las del Ministerio del Medio Ambiente y de la Superintendencia
del Medio Ambiente: solo las que estas normas responden, más los cinco productos
sin decreto de metas, que responde el registro de estado. Arriba del panel, el
tema que se está leyendo queda marcado.

**5. El alcance, junto a la pregunta.** Qué normas cubre el servicio se dice en
la bienvenida, bajo los ejemplos, y bajo la caja se recuerda que la página
orienta pero no reemplaza la norma vigente ni una asesoría legal. Es donde se
lee antes de preguntar, como recomienda la misma guía de Nielsen Norman Group
para los avisos.

**6. La marca de leyrep.cl.** Los colores, radios, sombras y la curva de las
animaciones se tomaron de las variables CSS del sitio: azul `#006d8f`, navy
`#16324b`, verde `#96d35f` y verde oscuro `#4b6a30`. Cada norma lleva un color,
el mismo en las etiquetas de fuentes y en las preguntas frecuentes: navy la Ley
REP, azul el decreto de envases, verde oscuro el de neumáticos y ocre los
productos sin decreto. La caja de pregunta es una cápsula con el botón azul,
como el buscador del sitio, y el anillo del fondo repite los colores del logo.
La fuente es Atkinson Hyperlegible Next y no Inter, la del sitio: distingue los
caracteres que se confunden, como el cero y la O, o el uno, la ele y la i
mayúscula, y la página está llena de números de artículos, decretos y
porcentajes.

**7. Poco movimiento.** Cada mensaje aparece con un desplazamiento corto, los
tres puntos se mueven mientras espera y la página baja hasta la pregunta nueva.
No hay otras animaciones. Con «reducir movimiento» activado en el sistema, no
hay ninguna, y la página salta en vez de deslizarse.

**8. Autocontenida.** La página no pide nada a otro sitio: la fuente y los
logos van dentro del archivo como datos en base64, y los íconos, como dibujos
SVG en el mismo archivo. Así funciona sin internet, como el resto de la
solución, y no avisa a terceros de quién la usa. `tests/test_interfaz.py` lo
comprueba: la página no puede cargar hojas de estilo ni programas de fuera.

**9. Lo que devuelve la API nunca se interpreta como HTML.** El texto se arma
con nodos y `textContent`; solo se enlazan direcciones que empiezan con
`https://`, y los íconos son fijos de la página, no datos de la API. La prueba
de la interfaz rechaza `innerHTML` en todo el archivo.

## Accesibilidad

- Contraste WCAG AA en todo el texto (al menos 4,5 a 1). Se midió el 18 de
  diciembre en 424 textos de cuatro estados: la bienvenida, una respuesta de
  cada tipo con las fuentes abiertas, el panel de preguntas frecuentes y un
  error con la API apagada. El más bajo, 4,98 a 1, es el gris del código de la
  consulta, del ejemplo de la caja y de la nota del panel.
- Foco visible: un contorno azul de 3 píxeles en todo lo que se puede enfocar.
- Teclado: Enter envía, Mayúscula y Enter hacen un salto de línea, y Escape
  cierra el panel de preguntas frecuentes.
- Lectores de pantalla: el estado («Buscando en las normas…», «Respuesta
  lista», «Conversación nueva») se anuncia con `aria-live`; cada marca de cita
  dice «Ver la fuente n»; los íconos son decorativos y se ocultan; los enlaces
  del pie dicen que se abren en otra pestaña.
- Se usa desde 320 píxeles de ancho sin desplazarse hacia el lado. En el
  teléfono, los ejemplos van en una columna, «Nueva conversación» queda solo con
  su ícono y los enlaces del pie siguen a la vista.

## Recursos y licencias

| Recurso | Origen | Uso |
| --- | --- | --- |
| Fuente Atkinson Hyperlegible Next, latín, peso variable | Braille Institute, licencia SIL Open Font License 1.1; el archivo latino de peso variable que distribuye Fontsource | Toda la página, 34 KB |
| Logo de LeyREP | De LeyREP, el mismo equipo del autor, que autorizó su uso y el de los colores de leyrep.cl | La barra superior y el avatar del asistente, 128 por 128 píxeles en WebP, y el pie, donde enlaza a leyrep.cl en otra pestaña |
| Logo de BrandonHC | La marca personal del autor | El pie de la página, donde enlaza a brandonhc.cl en otra pestaña |
| Íconos | Dibujados para esta página, en SVG sobre una grilla de 24 píxeles | Los ejemplos, las preguntas frecuentes y los botones |

Para cambiar uno de ellos, se reemplaza su texto en base64 en
`interfaz/pagina.html` (por ejemplo, con `base64 -w0 logo.webp`).

## Lo que no se cambió

La ruta `/preguntar`, los identificadores de los que dependen las pruebas
(`formulario`, `pregunta`, `enviar` y `estado`) y la forma de mostrar los
errores de la API. Las pruebas de la interfaz pasan igual que antes, y
`verificar_stack` solo pide la página y la ruta. Los identificadores de la respuesta del formulario (`resultado`,
`respuesta`, `bloque-fuentes`, `fuentes` y `traza`) ya no existen: cada
respuesta es un mensaje nuevo de la conversación, y ninguna prueba ni
verificador los usaba.

## Otras fuentes consultadas

- [Fuentes en las respuestas de los asistentes (arXiv 2512.12207)](https://arxiv.org/pdf/2512.12207):
  cómo la forma de presentar las fuentes cambia la confianza de quien lee.
- [Guía de interfaces de chat con IA](https://dev.to/greedy_reader/ai-chat-ui-best-practices-designing-better-llm-interfaces-18jj):
  citas numeradas con fichas de fuente y contraste AA.
- [CoCounsel, de Thomson Reuters](https://legal.thomsonreuters.com/blog/beyond-chatbots-how-cocounsel-legal-delivers-ai-legal-research-you-can-trust/):
  en investigación legal, cada respuesta debe poder rastrearse hasta su fuente.
