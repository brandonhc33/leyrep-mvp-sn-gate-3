# Documentación del proyecto

Índice de los documentos y de las entregas del programa. Los documentos son
del proyecto; cada entrega del programa es un corte de este repositorio en un
momento dado, marcado con una etiqueta de git.

## Diseño

| Documento | Contenido |
| --- | --- |
| [ficha_diseno_funcional.md](ficha_diseno_funcional.md) | Problema, requerimientos y alcance, arquitectura, criterios de aceptación y plan por hitos. |
| [diagrama_arquitectura.png](diagrama_arquitectura.png) | Diagrama de la sección 3 de la ficha. Su fuente es [diagrama_arquitectura.dot](diagrama_arquitectura.dot). |
| [revision_alcance.md](revision_alcance.md) | Hallazgos de la autorrevisión del alcance y la decisión sobre cada uno. |

## Despliegue

| Documento | Contenido |
| --- | --- |
| [../README.md](../README.md) | Qué hace y sus limitaciones; requisitos, instalación, configuración, arranque, comprobación, apagado, pruebas, problemas frecuentes, decisiones técnicas y estructura. Lo comprueba `python -m verificacion.verificar_readme`, y `python -m verificacion.probar_en_frio` lo sigue en un clon limpio. |
| [diario_de_friccion.md](diario_de_friccion.md) | Las 14 fricciones de seguir el proyecto con un README de seis líneas, con la sección que habría evitado cada una. Lo siguió un agente sin contexto, no una persona. Lo cuenta `python -m verificacion.contar_friccion`. |
| [api.md](api.md) | Generado: la referencia de la API, con las reglas de cada ruta, sus errores y 13 ejemplos ejecutados contra el servicio. Lo escribe `python -m verificacion.generar_api_md`; con `--comprobar`, avisa si está viejo. |
| [prueba_transferencia.md](prueba_transferencia.md) | Generado: dos pasadas de un lector sin contexto que puso el servicio en marcha solo con el README y la referencia de la API, con cada observación, su causa y su arreglo. Lo hizo un agente, no una persona. Lo escribe `python -m verificacion.registrar_transferencia --escribir` y lo comprueba `python -m verificacion.verificar_transferencia`. |
| [decisiones.md](decisiones.md) | Las decisiones técnicas, cada una con su contexto, lo que se descartó y lo que cuesta. |
| [limitaciones.md](limitaciones.md) | Lo que el servicio no hace bien, con su origen en el código, el riesgo que la cubre, su efecto y lo que se decidió. Lo comprueba, junto con las decisiones, `python -m verificacion.verificar_decisiones`. |
| [verificacion_cruzada.md](verificacion_cruzada.md) | Los seis criterios de levantar, comprobar y apagar la solución siguiendo solo el README, con los hallazgos y la decisión sobre cada uno. La hizo un agente sin contexto, no una persona, y la comprueba `python -m verificacion.verificar_entrega`. |

## Pruebas

| Documento | Contenido |
| --- | --- |
| [registro_pruebas.md](registro_pruebas.md) | Última ejecución de la tabla de casos contra el servicio en marcha. Lo escribe `python -m verificacion.registrar_pruebas`. |
| [pruebas_parciales.md](pruebas_parciales.md) | Qué pruebas tiene cada componente y qué defecto sembrado vieron. |
| [diagnosticos.md](diagnosticos.md) | Dos fallos de integración: el síntoma, dónde se rompió, la causa y qué lo evita. |
| [matriz_pruebas.md](matriz_pruebas.md) | Última ejecución de la matriz de pruebas: cada escenario válido, inválido o de borde, qué requisito cubre, su resultado y el hallazgo que dejó. Lo escribe `python -m verificacion.ejecutar_matriz --escribir`. |
| [medicion_preguntas.md](medicion_preguntas.md) | Generado: CA-11 con las 24 preguntas propias, escritas después de fijar el umbral: el artículo esperado de cada una, las normas que citan las cruzadas y la abstención en las fuera de alcance. Lo escribe `python -m verificacion.medir_preguntas --escribir`. |

## Riesgos y defensas

| Documento | Contenido |
| --- | --- |
| [mitigaciones.md](mitigaciones.md) | Qué se ataca y con qué defensa, el resultado de la batería de ataques, alucinaciones y fugas, el estado de partida sin defensas, los criterios CA-07, CA-08 y CA-10 en memoria y en los contenedores, y los casos provocados. |
| [registro_alucinaciones.md](registro_alucinaciones.md) | Cada sonda de alucinación, la regla que la ve y la decisión sobre las que escapan. Lo escribe `python -m verificacion.registrar_alucinaciones --escribir`. |
| [matriz_riesgos.md](matriz_riesgos.md) | Los riesgos con su origen, mitigación, evidencia ejecutable, estado y riesgo residual, ordenados por lo que queda. Lo escribe `python -m verificacion.riesgos --escribir`. |

## Defensa

| Documento | Contenido |
| --- | --- |
| [defensa.md](defensa.md) | El guion de la defensa técnica de 8 minutos: problema, arquitectura, riesgos y límites, demo y cierre, con sus diapositivas. Lo mide `python -m verificacion.medir_guion`: el tiempo de cada parte y que cada cifra e identificador que cita exista en el proyecto. |

## Ejecución completa

| Documento | Contenido |
| --- | --- |
| [bitacora_ajustes.md](bitacora_ajustes.md) | La línea de base de los escenarios, la clasificación de sus fallas y cada ajuste con su cifra antes y después, conservado o descartado. |
| [registro_ejecucion.md](registro_ejecucion.md) | La última ejecución completa: con qué piezas reales o simuladas corrió, el resultado de cada escenario, qué se observó y qué no se probó. Su zona automática la escribe `python -m verificacion.registrar_ejecucion`. |
| [respaldos.md](respaldos.md) | El respaldo del modelo real: cuándo entra, cómo se ve y cuándo se retira. |
| [prueba_modelo_real.md](prueba_modelo_real.md) | La primera prueba con Gemini: lo que encontró, la revisión a mano de las 10 consultas y la matriz de pruebas con el modelo real. |
| [respuestas_modelo_real.md](respuestas_modelo_real.md) | Generado: las 10 respuestas de Gemini con el texto de los fragmentos que citan. |

## Entregas del programa

Cada fila se completa cuando el hito correspondiente termina. La columna
«Comprobación» es el comando que debe terminar bien antes de entregar. Lo que
pide cada formulario de entrega Core, con la salida de sus verificadores sobre
la etiqueta de su bloque, está en [entregas.md](entregas.md).

| Bloque | Entrega | Archivos | Comprobación | Etiqueta | Estado |
| --- | --- | --- | --- | --- | --- |
| 33 y 34 | Ficha de diseño funcional | `docs/ficha_diseno_funcional.md`, `docs/diagrama_arquitectura.png`, `docs/revision_alcance.md` | `python -m verificacion.verificar_ficha_completa` | `bloque-34` | Hecho, con autorrevisión del alcance |
| 35 y 36 | Endpoints con casos válidos e inválidos | `servicio/`, `datos/`, `ingesta/`, `verificacion/casos.py`, `tests/`, `verificacion/cliente_externo.py`, `verificacion/registrar_pruebas.py`, `verificacion/verificar_servicio.py`, `docs/registro_pruebas.md`, `requirements.txt`, `requirements-dev.txt` | `python -m pytest -q`, `python -m verificacion.verificar_servicio` y, con el servicio en marcha, `python -m verificacion.registrar_pruebas` | `bloque-36` | Hecho con las tres normas |
| 37 y 38 | Imagen y composición de servicios | `Dockerfile`, `.dockerignore`, `compose.yaml`, `.env.example`, `interfaz/`, `README.md`, `verificacion/verificar_dockerfile.py`, `verificacion/verificar_imagen.py`, `verificacion/buscar_secretos.py`, `verificacion/verificar_stack.py`, `verificacion/verificar_entrega.py`, `docs/verificacion_cruzada.md` | `python -m verificacion.verificar_stack` y `python -m verificacion.verificar_entrega` | `bloque-38` | Hecho. La verificación cruzada se hizo el 13 de diciembre, después de la etiqueta, con un agente sin contexto: entrega 7 de 7 |
| 39 a 41 | Ejecución completa registrada | `servicio/contratos.py`, `tests/parciales/`, `verificacion/diagnostico.py`, `verificacion/verificar_defectos.py`, `verificacion/verificar_parciales.py`, `verificacion/escenarios.py`, `verificacion/ejecutar_escenarios.py`, `verificacion/verificar_ejecucion.py`, `verificacion/registrar_ejecucion.py`, `verificacion/verificar_registro.py`, `docs/pruebas_parciales.md`, `docs/diagnosticos.md`, `docs/bitacora_ajustes.md`, `docs/registro_ejecucion.md`, `docs/respaldos.md` | `python -m verificacion.verificar_parciales` y, con la solución en marcha, `python -m verificacion.verificar_ejecucion` y `python -m verificacion.verificar_registro` | `bloque-41` | Parciales 5 de 5. Ejecución 4 de 5: se cumplen 26 de 28 escenarios. Registro 6 de 6 |
| 42 y 43 | Matrices de pruebas y de riesgos | `verificacion/matriz_pruebas.py`, `verificacion/ejecutar_matriz.py`, `verificacion/verificar_matriz.py`, `verificacion/mirar.py`, `tests/parciales/test_matriz.py`, `docs/matriz_pruebas.md`; `servicio/seguridad.py`, `servicio/fundamentacion.py`, `verificacion/dobles.py`, `verificacion/ataques.py`, `verificacion/alucinaciones.py`, `verificacion/consultas_prueba.py`, `verificacion/registrar_alucinaciones.py`, `verificacion/verificar_mitigaciones.py`, `verificacion/medir_consultas.py`, `verificacion/riesgos.py`, `verificacion/verificar_riesgos.py`, `tests/parciales/test_seguridad.py`, `tests/parciales/test_fundamentacion.py`, `tests/test_filtro_api.py`, `docs/mitigaciones.md`, `docs/registro_alucinaciones.md`, `docs/matriz_riesgos.md` | `python -m verificacion.verificar_matriz`, `python -m verificacion.verificar_mitigaciones` y `python -m verificacion.verificar_riesgos` | `bloque-43` | Matriz de pruebas 6 de 6: 14 de 17 escenarios y 3 limitaciones declaradas; MP-13 encontró un defecto, corregido con su prueba. Mitigaciones 23 de 23, con 4 limitaciones declaradas; CA-07, CA-08 y CA-10 se cumplen en memoria y en los contenedores. Matriz de riesgos 6 de 6, con 11 riesgos |
| 44 y 45 | README, decisiones y limitaciones | `README.md`, `.env.example`, `docs/diario_de_friccion.md`, `verificacion/contar_friccion.py`, `verificacion/verificar_readme.py`, `verificacion/probar_en_frio.py`, `tests/parciales/test_readme.py`; `verificacion/ejemplos_api.py`, `verificacion/generar_api_md.py`, `docs/api.md`, `tests/test_api_md.py`, `verificacion/transferencia.py`, `verificacion/registrar_transferencia.py`, `verificacion/verificar_transferencia.py`, `docs/prueba_transferencia.md`, `tests/parciales/test_transferencia.py`, `docs/decisiones.md`, `docs/limitaciones.md`, `verificacion/verificar_decisiones.py`, `tests/parciales/test_decisiones.py` | `python -m verificacion.verificar_readme`, `python -m verificacion.contar_friccion --readme README.md`, `python -m verificacion.generar_api_md --comprobar`, `python -m verificacion.verificar_transferencia`, `python -m verificacion.verificar_decisiones`, `python -m verificacion.verificar_riesgos` y, con todo guardado en git, `python -m verificacion.probar_en_frio` | `bloque-45` | Hecho: README 8 de 8, prueba en frío 5 de 5, transferencia 6 de 6 en la segunda pasada, decisiones 7 de 7 y riesgos 6 de 6 |
| S2 | Gate 3: guion de la defensa; demostración, rúbrica y verificador | `docs/defensa.md`, `verificacion/medir_guion.py`, `tests/parciales/test_guion.py`; el resto, por crear | `python -m verificacion.medir_guion`; el resto, por definir | `gate-3` | Guion 8 de 8. Faltan el ensayo de la demostración, la rúbrica y el verificador |

## Diferencia con la estructura del programa

El programa guarda los verificadores en la raíz del repositorio
(`python verificar_ficha.py`). Aquí están en el paquete `verificacion/`, con
los mismos nombres, y se ejecutan como módulos
(`python -m verificacion.verificar_ficha`). Lo mismo vale para la tabla de
casos (`casos.py`), los escenarios, el cliente externo, los registros y la
matriz de pruebas (`matriz_pruebas.py`, `ejecutar_matriz.py`, `mirar.py`) y lo
del bloque 43 (`dobles.py`, `ataques.py`, `alucinaciones.py`,
`registrar_alucinaciones.py`, `verificar_mitigaciones.py`, `riesgos.py`,
`verificar_riesgos.py`), del bloque 44 (`contar_friccion.py`,
`verificar_readme.py`, `probar_en_frio.py`) y del bloque 45 (`ejemplos_api.py`,
`generar_api_md.py`, `transferencia.py`, `registrar_transferencia.py`,
`verificar_transferencia.py`, `verificar_decisiones.py`). La raíz queda
para lo que define el proyecto: el README, la composición y las imágenes.

Las pruebas del generador de la referencia (`test_api_md.py`) van en `tests/`
y no en `tests/parciales/`, como pide la actividad, porque ejecutan la
aplicación entera en memoria, y `verificar_parciales` no lo permite en las
parciales.
