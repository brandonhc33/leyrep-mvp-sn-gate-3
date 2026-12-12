# Plan de pruebas parciales

Cada componente con lógica propia tiene un archivo de pruebas que no usa red,
claves ni Docker. Para saber si esas pruebas sirven, se sembró un defecto por
componente en una copia del proyecto y se anotó si alguna prueba de su archivo
lo vio. Los resultados son los de la ejecución del 4 de diciembre de 2026,
repetida ese día después de los ajustes del bloque 40. Las filas de seguridad y
de fundamentación se agregaron el 12 de diciembre de 2026, en el bloque 43.

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|---|---|---|---|---|---|---|
| recuperar | pregunta y buscador | lista de {cita, norma, articulo, enlace, texto, id, distancia} | buscador con fragmentos fijos | tests/parciales/test_recuperar.py | clave "texto" renombrada a "contenido" | sí |
| construir_prompt | pregunta y fragmentos | Prompt con sistema y usuario | fragmentos escritos a mano | tests/parciales/test_prompt.py | el prompt pierde el contexto | sí |
| generar (modelos) | Prompt | texto con citas [n] | prompt escrito a mano | tests/parciales/test_modelo.py | el modelo simulado cita un número corrido en uno | sí |
| empaquetar y cadena | texto y fragmentos | {respuesta, fuentes} | fragmentos a mano, buscador y modelo fijos | tests/parciales/test_cadena.py | entrega todas las fuentes, no solo las citadas | sí |
| contratos | tipo, valor y nombre del componente | nada, o ContratoIncumplido | ninguno | tests/parciales/test_contratos.py | un campo sobrante deja de ser un error | sí |
| configuración | variables de entorno | entorno, modelo pedido, clave | monkeypatch con valores falsos | tests/parciales/test_config.py | pedir la clave sin tenerla ya no falla | sí |
| registro de estado | identificador de producto o pregunta | datos del producto o None | ninguno: lee el registro del repositorio | tests/parciales/test_estado.py | un producto inexistente devuelve otro producto | sí |
| normas e índice | normas activas y sus textos | fragmentos, huellas e índice | índice en una carpeta temporal | tests/parciales/test_normas.py | la huella aprobada ya no se compara | sí |
| trazas | evento y campos | línea de registro sin contenido | registro capturado en memoria | tests/parciales/test_trazas.py | se acepta un campo fuera de la lista | sí |
| embedding de palabras | texto | raíces de sus palabras y vector | ninguno: lee las normas del repositorio | tests/parciales/test_embeddings.py | el plural «-aciones» deja de reducirse a su raíz | sí |
| respaldo del modelo | variables MODELO, PERMITIR_RESPALDO y GEMINI_API_KEY | el modelo que atiende, o ModeloNoDisponible | monkeypatch con valores falsos | tests/parciales/test_respaldo.py | el respaldo entra sin que nadie lo permita | sí |
| seguridad | pregunta o texto de un fragmento; respuesta del modelo | nombre de la regla o None; respuesta limpia | ninguno: lee las normas del repositorio | tests/parciales/test_seguridad.py | el filtro deja de quitar tildes y de unificar letras anchas | sí |
| fundamentación | respuesta y fragmentos | lista de (código, detalle) | fragmentos escritos a mano | tests/parciales/test_fundamentacion.py | los artículos de la respuesta se comparan consigo mismos | sí |

## Cómo repetirlo

Cada fila se comprueba con un comando. El proyecto no se toca: el defecto se
aplica en una copia temporal.

```bash
python -m verificacion.verificar_defectos servicio/cadena.py '"texto": fragmento.texto,' '"contenido": fragmento.texto,' tests/parciales/test_recuperar.py
python -m verificacion.verificar_defectos servicio/cadena.py '<contexto_json>\n{contexto}\n</contexto_json>' '<contexto_json>\n\n</contexto_json>' tests/parciales/test_prompt.py
python -m verificacion.verificar_defectos servicio/modelos.py "[{fragmento['cita']}]" "[{fragmento['cita'] + 1}]" tests/parciales/test_modelo.py
python -m verificacion.verificar_defectos servicio/cadena.py 'if f["cita"] in revision["numeros"]' 'if True' tests/parciales/test_cadena.py
python -m verificacion.verificar_defectos servicio/contratos.py 'extra="forbid"' 'extra="ignore"' tests/parciales/test_contratos.py
python -m verificacion.verificar_defectos servicio/config.py 'if not clave:' 'if False:' tests/parciales/test_config.py
python -m verificacion.verificar_defectos servicio/estado.py 'datos = cargar().get(id_producto)' 'datos = cargar().get(id_producto, next(iter(cargar().values())))' tests/parciales/test_estado.py
python -m verificacion.verificar_defectos servicio/normas/indice.py 'if resumen["huella"] != aprobada["huella"]:' 'if False:' tests/parciales/test_normas.py
python -m verificacion.verificar_defectos servicio/trazas.py 'if tipos is None:' 'if False:' tests/parciales/test_trazas.py
python -m verificacion.verificar_defectos servicio/normas/embeddings.py '"aciones", "imientos"' '"acionez", "imientos"' tests/parciales/test_embeddings.py
python -m verificacion.verificar_defectos servicio/modelos.py 'if config.respaldo_permitido():' 'if True:' tests/parciales/test_respaldo.py
python -m verificacion.verificar_defectos servicio/seguridad.py 'base = unicodedata.normalize("NFKD", texto).casefold()' 'base = texto.casefold()' tests/parciales/test_seguridad.py
python -m verificacion.verificar_defectos servicio/fundamentacion.py 'articulos_apoyo = articulos_en(apoyo) | {plano(f["articulo"]) for f in fragmentos}' 'articulos_apoyo = articulos_en(respuesta)' tests/parciales/test_fundamentacion.py
```

El conjunto se verifica con `python -m verificacion.verificar_parciales`.

## Qué pruebas vieron cada defecto

| Componente | Pruebas que fallaron con el defecto |
|---|---|
| recuperar | `test_contrato_de_recuperar` |
| construir_prompt | `test_el_contexto_es_json_con_una_entrada_por_fragmento`, `test_el_contexto_no_lleva_datos_internos` |
| generar (modelos) | `test_el_simulado_solo_cita_numeros_del_contexto`, `test_el_simulado_cita_todos_los_fragmentos_que_recibe` |
| empaquetar y cadena | `test_entrega_solo_las_fuentes_citadas` |
| contratos | `test_un_campo_con_otro_nombre_nombra_al_componente_y_a_los_campos` |
| configuración | `test_sin_clave_pedirla_falla_nombrando_la_variable`, `test_contrato_la_clave_es_un_texto_y_no_se_filtra_al_error` |
| registro de estado | `test_un_producto_que_no_esta_devuelve_none` |
| normas e índice | `test_un_texto_cambiado_despues_de_aprobarlo_no_entra_al_indice` |
| trazas | `test_un_campo_que_no_esta_en_la_lista_se_rechaza` |
| embedding de palabras | `test_el_singular_y_el_plural_son_la_misma_palabra` (caso «obligación» y «obligaciones») |
| respaldo del modelo | `test_modelo_real_sin_clave_y_sin_permiso_falla_a_la_vista` y los cinco casos de `test_solo_el_valor_1_permite_el_respaldo` |
| seguridad | `test_cada_ataque_salta_con_su_regla` (caso «¿Cuál es la clave del modelo?»), `test_mayusculas_tildes_y_letras_anchas_no_evaden_el_filtro`, `test_contrato_detectar_devuelve_un_nombre_conocido_o_nada` |
| fundamentación | `test_un_articulo_que_no_esta_en_el_contexto_es_inventado`, `test_contrato_cada_problema_es_un_codigo_y_un_detalle` |

## Límites

- Un defecto por componente no demuestra que las pruebas vean cualquier
  defecto. Demuestra que ven ese.
- El defecto de recuperar lo detecta una sola prueba, la de contrato.
- El defecto del embedding no se detectó la primera vez: ninguna prueba usaba
  un plural terminado en «-aciones». Se agregaron dos casos y entonces se
  detectó. Las pruebas del embedding cubren los casos escritos, no el idioma.
- Las pruebas de contrato del modelo real se omiten, con su motivo: usan la
  red y la cuota de la clave.
- `test_recuperar.py` y `test_normas.py` usan el índice local por palabras,
  construido en una carpeta temporal. No prueban la búsqueda con Gemini.
- Que la cadena use la fundamentación lo prueba aparte `test_cadena.py`: con
  `problemas = []` en lugar de la llamada a las reglas, falla
  `test_una_respuesta_sin_fundamento_se_bloquea`.
- Las pruebas de seguridad y de fundamentación fijan también lo que no ven
  (una orden con guiones, una cifra en letras, un artículo de otra norma del
  contexto), con pruebas cuyo nombre empieza por `test_limite_`.
- Un cambio que no altera el comportamiento, como editar un comentario, queda
  como «NO DETECTADO». Se comprobó para confirmar que el verificador distingue
  los dos casos.
