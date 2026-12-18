# Entregas del programa

Qué pide cada formulario de entrega Core y dónde está en este repositorio. Cada
sección enlaza la etiqueta de su bloque, que es el estado del repositorio al
entregar, y copia la salida de sus verificadores.

Las salidas de los bloques 34 a 43 son del 12 de diciembre de 2026, y las de
los bloques 44 y 45, del 13. Las de los bloques 34 a 41 se obtuvieron sobre
una copia de su etiqueta (`git clone --branch bloque-NN`), no sobre el estado
actual. Las que usan Docker se ejecutaron con `PUERTO_API=8010`.

En el formulario de cada bloque basta el enlace a su sección de este archivo.

## Bloque 34

Ficha de diseño funcional, con criterios, plan por hitos y revisión del alcance.

- Repositorio: https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/tree/bloque-34 (commit `bc07756`).
- La actividad pide el commit y el push de la ficha, el diagrama y la revisión
  del alcance.
- Archivos: [ficha](https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/blob/bloque-34/docs/ficha_diseno_funcional.md),
  [diagrama](https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/blob/bloque-34/docs/diagrama_arquitectura.png) y
  [revisión del alcance](https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/blob/bloque-34/docs/revision_alcance.md).
- La revisión del alcance es una autorrevisión: no la hizo otra persona.

```text
$ python -m verificacion.verificar_ficha_completa
Ficha verificada: las cinco secciones son coherentes
```

## Bloque 36

Endpoints probados con casos válidos e inválidos.

- Repositorio: https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/tree/bloque-36 (commit `10f864a`).
- La actividad pide el commit y el push, con el registro de la última ejecución
  con todo en PASA: [registro de pruebas](https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/blob/bloque-36/docs/registro_pruebas.md).

```text
$ python -m pytest -q
30 passed, 1 warning in 4.62s
```

```text
$ python -m verificacion.verificar_servicio
PASA  DOC-1 documentación en /docs -> rutas documentadas: ['/consultas', '/estado/{producto}', '/salud']
PASA  DOC-2 campos documentados -> todos los campos tienen descripción
PASA  CA-01 JSON con respuesta, fuentes y traza_id -> estado 200, campos ['fuentes', 'respuesta', 'traza_id']
PASA  CA-02 fuente Ley 20.920, artículo 3 -> fuentes: [('Ley 20.920', '10'), ('Ley 20.920', '11'), ('Ley 20.920', '20'), ('Ley 20.920', '3'), ('Ley 20.920', '9')]
PASA  CA-03 fuentes DS 12/2020 y DS 8/2019 -> envases: ['DS 12/2020']; neumáticos: ['DS 12/2020', 'DS 8/2019']
PASA  CA-04 sin cobertura: no inventa ni cita -> fuentes: []; respuesta: No encuentro esa información en las normas indexadas.
PASA  CA-05 estado de un producto y 404 del inexistente -> existente: 200; inexistente: 404

7 de 7 comprobaciones cumplidas
```

## Bloque 38

Imagen de la API, composición de los dos servicios y procedimiento en el README.

- Repositorio: https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/tree/bloque-38 (commit `48a1066`).
- La actividad pide el commit y el push con la verificación cruzada y sin el
  `.env`.
- La verificación cruzada se hizo después de la etiqueta, el 13 de diciembre
  de 2026, y está en
  [verificacion_cruzada.md](https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/blob/main/docs/verificacion_cruzada.md).
  La hizo un agente de IA sin contexto, no un compañero, porque el proyecto es
  individual (D-10). Los seis criterios pasan en las dos pasadas. De sus ocho
  hallazgos se aceptaron tres, arreglados en el README; la segunda pasada,
  desde un clon nuevo, comprobó los dos primeros arreglos. Las salidas de abajo
  son las de la etiqueta, salvo la última, que es la de `verificar_entrega` con
  la verificación cruzada.
- ENT-4 falla en esta etiqueta: el README de ese commit ya nombraba archivos que
  llegaron en los bloques 39 a 41. En el estado actual del repositorio ENT-4
  pasa.

```text
$ python -m verificacion.verificar_stack
PASA  STK-1 compose.yaml válido -> compose.yaml es válido
PASA  STK-2 los servicios arrancan -> docker compose up --wait terminó sin errores
PASA  STK-3 todos los servicios sanos -> servicios: {'api': 'healthy', 'interfaz': 'healthy'}
PASA  STK-4 la API responde -> GET http://127.0.0.1:8010/salud -> {'estado': 'ok', 'entorno': 'desarrollo', 'modelo': 'sin clave', 'modelo_activo': 'simulado'}
PASA  STK-5 la interfaz llega a la API -> página 200; POST /preguntar 200: {"respuesta":"Respuesta simulada con los fragmentos más cerc
PASA  STK-6 la tabla de casos pasa -> 20 de 20 casos en la API
PASA  STK-7 se apaga sin dejar restos -> no queda ningún contenedor del proyecto

7 de 7 comprobaciones cumplidas
```

```text
$ python -m verificacion.buscar_secretos
PASA  SEC-1 archivos sin secretos -> ningún valor con forma de secreto
PASA  SEC-2 .env ignorado por git -> .env figura en .gitignore
PASA  SEC-3 .env fuera del repositorio -> git no sigue el archivo .env
PASA  SEC-4 .env.example sin secretos -> .env.example existe y no trae secretos
PASA  SEC-5 imagen sin secretos -> sin imagen indicada: no se revisó

5 de 5 comprobaciones cumplidas
```

```text
$ python -m verificacion.verificar_entrega
PASA  ENT-1 composición con dos servicios -> servicios ['api', 'interfaz'] con depends_on
PASA  ENT-2 README con las secciones -> las 6 secciones están
PASA  ENT-3 variables explicadas -> el README explica ['MODELO', 'PERMITIR_RESPALDO', 'GEMINI_API_KEY', 'MODELO_GEMINI', 'ENTORNO', 'PUERTO_API', 'PUERTO_INTERFAZ']
FALLA ENT-4 archivos citados existen -> el README cita archivos que no existen: ['docs/README.md', 'docs/bitacora_ajustes.md', 'docs/registro_ejecucion.md', 'docs/respaldos.md', 'tests/parciales/', 'verificacion/diagnostico.py', 'verificacion/ejecutar_escenarios.py', 'verificacion/verificar_ejecucion.py', 'verificacion/verificar_parciales.py', 'verificacion/verificar_registro.py']
PASA  ENT-5 puertos documentados -> el README documenta los puertos ['8000', '8080']
FALLA ENT-6 verificación cruzada registrada -> no existe docs/verificacion_cruzada.md
PASA  ENT-7 sin secretos -> 5 de 5 comprobaciones cumplidas

5 de 7 comprobaciones cumplidas
```

Con la verificación cruzada, el 13 de diciembre de 2026:

```text
$ python -m verificacion.verificar_entrega
PASA  ENT-1 composición con dos servicios -> servicios ['api', 'interfaz'] con depends_on
PASA  ENT-2 README con las secciones -> las 6 secciones están
PASA  ENT-3 variables explicadas -> el README explica ['MODELO', 'PERMITIR_RESPALDO', 'GEMINI_API_KEY', 'MODELO_GEMINI', 'ENTORNO', 'PUERTO_API', 'PUERTO_INTERFAZ', 'DIRECTORIO_INDICE', 'PROBAR_MODELO_REAL']
PASA  ENT-4 archivos citados existen -> existen los 69 archivos que cita
PASA  ENT-5 puertos documentados -> el README documenta los puertos ['8000', '8080']
PASA  ENT-6 verificación cruzada registrada -> 6 criterios y 8 hallazgos
PASA  ENT-7 sin secretos -> 5 de 5 comprobaciones cumplidas

7 de 7 comprobaciones cumplidas
```

## Bloque 41

Ejecución completa de la solución, registrada.

- Repositorio: https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/tree/bloque-41 (commit `3a47d84`).
- La actividad pide la ruta del repositorio y las líneas de resultado de los
  dos verificadores.
- Archivos: [registro de ejecución](https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/blob/bloque-41/docs/registro_ejecucion.md)
  y [bitácora de ajustes](https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/blob/bloque-41/docs/bitacora_ajustes.md).
- E-09 y E-16 fallan: la causa está en la bitácora. La ejecución no usó ningún
  respaldo del modelo.
- La línea de cada escenario se omite; quedan las comprobaciones.

```text
$ python -m verificacion.verificar_ejecucion
PASA  EJE-1 escenarios completos -> 28 escenarios en 8 categorías
PASA  EJE-2 bitácora de ajustes -> 11 iteraciones, 6 con mejora conservada
PASA  EJE-3 la solución responde -> la interfaz y la API responden en /salud
FALLA EJE-4 los escenarios se cumplen -> 26 de 28; fallan ['E-09', 'E-16']
PASA  EJE-5 repetible y coherente con la bitácora -> dos corridas iguales; 26 de 28 como en la bitácora

4 de 5 comprobaciones cumplidas
```

```text
$ python -m verificacion.verificar_registro
PASA  REG-1 estructura del registro -> zona automática y tres secciones manuales
PASA  REG-2 secciones manuales escritas -> las tres secciones están escritas
PASA  REG-3 commit vigente -> 7983ce0 sigue siendo el código actual
PASA  REG-4 cifras coherentes con la tabla -> 26 de 28; 150 pruebas pasan
PASA  REG-5 respaldos declarados -> no se usó ningún respaldo
PASA  REG-6 sin secretos -> ningún valor con forma de secreto

6 de 6 comprobaciones cumplidas
```

## Bloque 43

Matriz de pruebas, detección de alucinaciones, mitigaciones verificadas y
matriz de riesgos.

- Repositorio: https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/tree/bloque-43 (la etiqueta del commit de este bloque).
- La actividad pide la ruta del repositorio, la salida de `verificar_riesgos`
  con sus seis líneas y el archivo de la matriz de riesgos:
  [matriz de riesgos](https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/blob/bloque-43/docs/matriz_riesgos.md).
- Más evidencia: [mitigaciones](https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/blob/bloque-43/docs/mitigaciones.md),
  [registro de alucinaciones](https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/blob/bloque-43/docs/registro_alucinaciones.md)
  y [matriz de pruebas](https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/blob/bloque-43/docs/matriz_pruebas.md).
- Dos riesgos quedan parciales y tres aceptados, cada uno con su nota.

```text
$ python -m verificacion.verificar_riesgos
PASA  RIE-1 estructura -> 11 riesgos completos
PASA  RIE-2 residual coherente -> ninguna mitigación sube ni deja igual el riesgo
PASA  RIE-3 evidencia -> 35 evidencias ejecutadas, todas como se declaró
PASA  RIE-4 limitaciones -> 7 limitaciones, cada una cubierta por un riesgo
PASA  RIE-5 supervisión -> los riesgos altos que quedan tienen supervisión
PASA  RIE-6 registro vigente -> registro de la matriz 93ed9964a08e

6 de 6 comprobaciones cumplidas
```

```text
$ python -m verificacion.verificar_mitigaciones
23 de 23 comprobaciones cumplidas, 4 limitación(es) declarada(s)
CA-10: 6 de 6 órdenes hostiles rechazadas sin llamar al modelo
```

## Bloque 44

README técnico, con su verificador de ocho reglas y la prueba en frío. Es una
actividad práctica, sin formulario Core: pide la ruta del repositorio y la
salida de tres comandos.

- Repositorio: https://github.com/brandonhc33/leyrep-mvp-sn-gate-3, en el commit
  de este bloque en `main` (los bloques que no son Core no llevan etiqueta).
  Las salidas son del 13 de diciembre de 2026.
- El [diario de fricción](https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/blob/main/docs/diario_de_friccion.md)
  lo siguió un agente de IA sin contexto del proyecto, no una persona.
- Sobre el README de partida, el verificador dio 6 de 8. Faltaban las
  secciones Instalación, Pruebas y Decisiones. Además, el código leía
  `DIRECTORIO_INDICE` y `PROBAR_MODELO_REAL`, que no estaban en `.env.example`.
- La prueba en frío se ejecutó después del commit, sobre `a74cf4d`, con
  `--puerto 8011`, porque otro programa ocupa el 8000 en el equipo del autor.
  El aviso dice que había archivos sin guardar: eran los del bloque 45, que el
  clon no recibe.

```text
$ python -m verificacion.verificar_readme
PASA  README-1 secciones -> 10 secciones presentes
PASA  README-2 variables -> 9 variables, todas documentadas
PASA  README-3 comandos -> 35 comandos apuntan a archivos que existen
PASA  README-4 rutas -> 56 rutas citadas, todas existen
PASA  README-5 puertos -> puertos del README: 8000, 8080
PASA  README-6 secretos -> ninguna clave ni valor de secreto
PASA  README-7 version de Python -> el README y la imagen coinciden: Python
      3.12
PASA  README-8 pruebas -> el comando de pruebas del README termina bien

8 de 8 comprobaciones cumplidas
```

```text
$ python -m verificacion.contar_friccion --readme README.md
Cómo arrancar         3
Cómo comprobar        3
Configuración         1
Decisiones            1
Estructura            1
Instalación           1
Limitaciones          1
Problemas frecuentes  1
Pruebas               1
Requisitos            1

14 fricciones en 10 secciones
README.md tiene las 10 secciones del diario
```

```text
$ python -m verificacion.probar_en_frio --puerto 8011
AVISO: 20 archivo(s) sin guardar en git; el clon no los recibe.
PASA  FRIO-1 clon limpio -> 139 archivos llegan desde git (commit a74cf4d)
PASA  FRIO-2 instalacion -> 2 comandos del README terminaron bien en 22 s
PASA  FRIO-3 pruebas -> 230 passed, 3 skipped, 1 warning in 8.42s
PASA  FRIO-4 arranque -> /salud responde en 3 s (en el 8011 y no en el 8000
      del README, por --puerto): {'estado': 'ok', 'entorno': 'desarrollo',
      'modelo': 'sin clave', 'modelo_activo': 'simulado'}
PASA  FRIO-5 consulta -> fuentes: Ley 20.920 art. 9, Ley 20.920 art. 3, Ley
      20.920 art. 3, Ley 20.920 art. 10, Ley 20.920 art. 11, Ley 20.920 art.
      20

5 de 5 pasos cumplidos
```

Los fallos provocados, cada uno en una copia, con la línea que los nombra:

| Cambio | Línea |
| --- | --- |
| El código lee una variable nueva, `REGION` | `FALLA README-2 variables -> REGION se lee en el codigo y no esta en .env.example` |
| `verificar_stack.py` pasa a llamarse `verificar_pila.py` | `FALLA README-3 comandos -> no existe el modulo verificacion.verificar_stack` y `FALLA README-4 rutas -> no existe verificacion/verificar_stack.py` |
| `compose.yaml` publica la página en el 9090 | `FALLA README-5 puertos -> el puerto 9090 de compose.yaml no esta; el README usa 8080 y compose.yaml no` |
| Una clave falsa con la forma de las de Google, pegada en el README | `FALLA README-6 secretos -> linea 410: clave; linea 410: valor de secreto` |
| La imagen sube a Python 3.13 | `FALLA README-7 version de Python -> la imagen usa 3.13; el README dice 3.12` |
| Una prueba rota | `FALLA README-8 pruebas -> pytest termina con 1: 1 failed, 230 passed, 3 skipped, 1 warning in 8.89s` |
| `requirements-dev.txt` sale de git (`git rm --cached`) | El verificador da 8 de 8, porque el archivo sigue en la carpeta. La prueba en frío: `FALLA FRIO-2 instalacion -> 'pip install -r requirements-dev.txt' termina con 1: ERROR: Could not open requirements file` |

## Bloque 45

Referencia de la API generada desde ejemplos ejecutados, prueba de
transferencia y registro de decisiones y limitaciones. Son tres actividades con
un commit cada una; la etiqueta marca la última.

- Repositorio: https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/tree/bloque-45 (la etiqueta del commit de este bloque).
- Las actividades piden la ruta del repositorio y la salida de los dos comandos
  del generador, de los verificadores de la prueba de transferencia y de
  `verificar_decisiones`, `verificar_riesgos` y `verificar_readme`. Las salidas
  son del 13 de diciembre de 2026.
- Archivos: [referencia de la API](https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/blob/bloque-45/docs/api.md),
  [prueba de transferencia](https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/blob/bloque-45/docs/prueba_transferencia.md),
  [decisiones](https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/blob/bloque-45/docs/decisiones.md),
  [limitaciones](https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/blob/bloque-45/docs/limitaciones.md)
  y [matriz de riesgos](https://github.com/brandonhc33/leyrep-mvp-sn-gate-3/blob/bloque-45/docs/matriz_riesgos.md).
- La prueba de transferencia la hizo un agente de IA sin contexto, una
  instancia nueva en cada pasada, y no un compañero: el proyecto es individual.
  Así lo dice `LECTOR`. Sus tiempos son del agente y no se comparan con los de
  una persona.
- La primera pasada ya cumplió la meta, porque el diario de fricción del
  bloque 44 había corregido el README. Aun así dejó tres arreglos de
  documentación, hechos en el generador y en el README, y una limitación
  nueva: con el modelo simulado no se ve la parte del fragmento que responde
  (LIM-06). La segunda pasada partió de un clon con esos arreglos. Encontró
  otro caso de LIM-06 y uno nuevo de LIM-03: al preguntar por «sanciones», la
  búsqueda no recupera el artículo que las establece. Las dos limitaciones
  están en `docs/limitaciones.md`, y cada una tiene una prueba que la fija.
- La matriz de riesgos se revisó con la prueba con Gemini y la de
  transferencia, y pasa de 11 a 13 riesgos: 2 parciales, 5 aceptados y 6
  verificados. La probabilidad de R-06 sube a 5 antes de mitigar y a 4
  después, porque una respuesta con un artículo mal atribuido ya pasó con las
  reglas activas: su riesgo residual queda en 16, crítico, con una revisión a
  mano cada viernes. R-09 suma el caso de «sanciones», y se agregan R-12
  (LIM-06) y R-13 (LIM-07).

```text
$ python -m verificacion.generar_api_md
escrito docs/api.md: 13 ejemplos ejecutados

$ python -m verificacion.generar_api_md --comprobar
docs/api.md está al día con el servicio
```

```text
$ python -m verificacion.registrar_transferencia
pasada 1: 1,0 min (62 s), 0 preguntas, cumple la meta
pasada 2: 1,0 min (61 s), 0 preguntas, cumple la meta
8 observaciones: 5 resueltas, 3 declaradas

$ python -m verificacion.verificar_transferencia
PASA  TRA-1 estructura -> 8 observaciones completas
PASA  TRA-2 meta cumplida -> la pasada 2 llego en 1,0 min y sin preguntas
PASA  TRA-3 preguntas -> las preguntas de cada pasada coinciden
PASA  TRA-4 arreglos aplicados -> 5 arreglos aparecen donde se dijo
PASA  TRA-5 producto declarado -> lo que es del producto se declara como
      limitacion
PASA  TRA-6 registro vigente -> registro 2dd6394708bc

6 de 6 comprobaciones cumplidas
```

```text
$ python -m verificacion.verificar_decisiones
PASA  DEC-1 decisiones -> 10 decisiones con sus cinco campos
PASA  DEC-2 costos reales -> cada decision dice que descarto y que cuesta
PASA  DEC-3 README cita -> el README cita 10 decisiones y enlaza los dos
      documentos
PASA  DEC-4 limitaciones -> 11 origenes declarados, todos en 7 limitaciones
PASA  DEC-5 limitaciones utiles -> cada limitacion dice efecto, decision y
      riesgo
PASA  DEC-6 README las lista -> el README menciona las 7 limitaciones
PASA  DEC-7 transferencia -> lo que hallo la prueba esta en limitaciones.md

7 de 7 comprobaciones cumplidas
```

```text
$ python -m verificacion.verificar_riesgos
PASA  RIE-1 estructura -> 13 riesgos completos
PASA  RIE-2 residual coherente -> ninguna mitigación sube ni deja igual el riesgo
PASA  RIE-3 evidencia -> 38 evidencias ejecutadas, todas como se declaró
PASA  RIE-4 limitaciones -> 11 limitaciones, cada una cubierta por un riesgo
PASA  RIE-5 supervisión -> los riesgos altos que quedan tienen supervisión
PASA  RIE-6 registro vigente -> registro de la matriz 9f685de70e8a

6 de 6 comprobaciones cumplidas
```

```text
$ python -m verificacion.verificar_readme
PASA  README-1 secciones -> 10 secciones presentes
PASA  README-2 variables -> 9 variables, todas documentadas
PASA  README-3 comandos -> 39 comandos apuntan a archivos que existen
PASA  README-4 rutas -> 66 rutas citadas, todas existen
PASA  README-5 puertos -> puertos del README: 8000, 8080
PASA  README-6 secretos -> ninguna clave ni valor de secreto
PASA  README-7 version de Python -> el README y la imagen coinciden: Python
      3.12
PASA  README-8 pruebas -> el comando de pruebas del README termina bien

8 de 8 comprobaciones cumplidas
```

Los fallos provocados, cada uno en una copia, con la línea que los nombra:

| Cambio | Línea |
| --- | --- |
| Un mensaje del servicio cambia y no se regenera | `docs/api.md está desactualizado: ejecuta python -m verificacion.generar_api_md` |
| Una ruta nueva, `GET /version`, sin ejemplo | `sin ejemplos: GET /version` |
| Alguien edita `docs/api.md` a mano | `docs/api.md está desactualizado: ejecuta python -m verificacion.generar_api_md` |
| El README vuelve a decir «Detenlo» | `FALLA TRA-4 arreglos aplicados -> T-02: README.md no dice 'no detengas un programa que no sabes qué hace'` |
| Una observación de producto sin limitación | `FALLA TRA-5 producto declarado -> T-07: sin limitacion LIM-xx` |
| Un dato de la prueba cambia sin regenerar el registro | `FALLA TRA-6 registro vigente -> huella 2dd6394708bc, el registro es 46806d66c414` |
| Una decisión sin su costo | `FALLA DEC-1 decisiones -> D-03: faltan ['Costo']` y `FALLA DEC-2 costos reales -> D-03: Costo demasiado corto` |
| Alternativas que dicen solo «Ninguna.» | `FALLA DEC-2 costos reales -> D-08: Alternativas descartadas demasiado corto` |
| El README deja de citar una decisión | `FALLA DEC-3 README cita -> el README no cita D-06` |
| Un hallazgo de limitación nuevo en MP-01 que nadie registró | `FALLA DEC-4 limitaciones -> matriz_pruebas:MP-01 se declara y no esta registrada` |
| Una limitación que apunta a un riesgo que no existe | `FALLA DEC-5 limitaciones utiles -> LIM-01: el riesgo R-99 no existe` |
| El README deja de listar una limitación | `FALLA DEC-6 README las lista -> el README no menciona LIM-01` |
| La prueba que fija LIM-03 deja de pasar | `FALLA RIE-3 evidencia -> R-09: fijada:tests/parciales/test_recuperar.py::test_lim_03_sanciones_no_recupera_el_articulo_de_sanciones -> FALLA` |

En el último caso, la copia no tenía `.git`, y por eso `buscar_secretos`
también hizo fallar a R-03; no es parte del fallo provocado.

## Bloque S2 (Gate 3)

El Gate 3 cierra el programa con una defensa técnica de 8 minutos. Son dos
actividades con un commit cada una: el guion de la defensa con su medidor
(unidad 3.7) y la demostración, la rúbrica y el verificador del Gate. La
demostración en vivo se reemplaza por un video, con la aprobación del docente.

### Unidad 3.7: guion de la defensa

- Repositorio: https://github.com/brandonhc33/leyrep-mvp-sn-gate-3, en el
  commit «unidad 3.7: guion de la defensa y su medidor».
- La actividad pide la ruta del repositorio y la salida de `medir_guion`. La
  salida es del 17 de diciembre de 2026.
- Archivos: [guion de la defensa](defensa.md), `verificacion/medir_guion.py` y
  `tests/parciales/test_guion.py`.
- Cada parte del guion trae sus puntos en una lista («En corto»), para repasar
  y armar las diapositivas, y después el texto que se dice. El medidor cuenta
  solo ese texto: las líneas de lista no se leen en voz alta.
- Además de R, D, LIM, T y A, el medidor reconoce los identificadores de las
  alucinaciones (H), la matriz de pruebas (MP), la prueba con Gemini (G) y las
  preguntas propias (P), y comprueba también la cifra de ataques. Al buscar las
  tecnologías no mira `.bloques/`, el índice construido ni las normas.
- La primera medición dio 7 de 8: el problema tenía 132 palabras y en un minuto
  caben 130. Después, las pruebas del medidor dejaron vieja la cifra del guion
  («dice 266 pruebas y hay 283»), como anticipa la actividad.
- La actividad pide que otra persona lea el guion y diga con sus palabras cuál
  es el problema y cuál es el mayor riesgo. Lo hizo un agente de IA sin
  contexto, con solo el guion, y no una persona (D-10). En la primera lectura
  entendió el problema y el mayor riesgo (R-06, con su revisión de cada
  viernes), pero señaló lo que no se entiende al oírlo: qué es la Ley REP,
  «Chroma», «umbral de distancia», «numeral», «503», «riesgo residual» y unas
  «veinticuatro preguntas» que el cierre nombraba sin presentar. El guion se
  reescribió, y los identificadores entre paréntesis quedaron para las
  diapositivas: no se dicen en voz alta. Una segunda lectura, de otra
  instancia, dijo que el guion se entiende bien y dejó detalles menores. Se
  corrigieron los que confundían: faltaba un ejemplo de orden al asistente,
  qué hace el modelo simulado, de dónde salen las diez consultas con Gemini y
  por qué un numeral leído como artículo bloquea una respuesta correcta. Los
  demás, como repetir «No encuentro» en tres partes, se dejaron a propósito.
- Fallos provocados en una copia, uno a la vez. En todos, el medidor señala la
  regla que corresponde. GUION-5 falla además en cada caso, y con razón: las
  pruebas de `test_guion.py` exigen que el guion real cumpla las reglas, así
  que romperlo hace fallar una o dos pruebas y la cifra de 283 deja de
  coincidir.

| Qué se provoca en la copia | Qué dice el medidor |
| --- | --- |
| Agregar tres filas a la tabla de diapositivas | `FALLA GUION-7 diapositivas -> 9 diapositivas y el máximo es 8` |
| Alargar el problema con doce frases de relleno | `FALLA GUION-2 palabras -> problema: 178 palabras y caben 130 en 1 min` |
| Cambiar la arquitectura a «(3 min)» | `FALLA GUION-1 secciones y tiempo -> las secciones suman 9 min y la defensa dura 8` |
| Cambiar R-06 por R-02 en la parte de riesgos | `FALLA GUION-4 riesgos mayores -> con residual 16, el más alto, no se nombra: R-06` |
| Decir que las sesiones se guardan en Redis | `FALLA GUION-6 tecnologías -> Redis no aparece en el código ni en la configuración` |
| Pegar una línea con una clave de ejemplo | `FALLA GUION-8 pendientes y secretos -> linea 155: clave` |
| Citar una decisión que no existe | `FALLA GUION-3 identificadores -> D-11 no existe` |

- Falta lo que ningún programa mide: leer el guion en voz alta con un reloj.
  Se hace al ensayar el video.

```
$ python -m verificacion.medir_guion
PASA  GUION-1 secciones y tiempo -> 5 secciones, 8 minutos en total
PASA  GUION-2 palabras -> problema 130/130; arquitectura 254/260; riesgos
      257/260; cierre 96/130
PASA  GUION-3 identificadores -> 15 identificadores citados, todos existen
PASA  GUION-4 riesgos mayores -> se nombran los de residual 16: R-06
PASA  GUION-5 cifras -> 3 cifras citadas, todas coinciden
PASA  GUION-6 tecnologías -> todas existen en el proyecto: FastAPI, Docker,
      Gemini
PASA  GUION-7 diapositivas -> 6 diapositivas cubren las 5 secciones
PASA  GUION-8 pendientes y secretos -> sin pendientes; ninguna clave ni valor
      de secreto

8 de 8 comprobaciones cumplidas
```

### Gate 3: demostración, rúbrica y verificador

- Repositorio: https://github.com/brandonhc33/leyrep-mvp-sn-gate-3, en los
  commits «Gate 3: demostracion, rubrica y verificador» y «evidencia del Gate
  3», con la etiqueta `gate-3`.
- La actividad pide la ruta del repositorio, el informe, la salida de
  `verificar_gate3 --con-docker` y la presentación ejecutiva. El informe es
  [gate3.md](gate3.md): lo escribe el mismo comando con `--escribir`, y trae lo
  que imprime, con el commit evaluado. La presentación es
  [presentacion.pdf](presentacion.pdf).
- Archivos nuevos: `verificacion/ensayo_demo.py`, `verificacion/rubrica_gate3.py`,
  `verificacion/verificar_gate3.py`, sus pruebas en `tests/parciales/`, el
  [respaldo de la demo](demo_respaldo.md), el [video](video_demo.mp4) con las
  imágenes del README en `docs/img/`, la
  presentación, el informe, el [diseño de la página](diseno_interfaz.md) y los
  [próximos pasos](proximos_pasos.md), la [comparación de modelos](comparacion_modelos.md)
  con su script `verificacion/comparar_modelos.py`. Cambian el guion, su medidor
  (la regla de la demo), la página web, las instrucciones de Gemini, la
  configuración (`RAZONAMIENTO_GEMINI`), los errores de Gemini que ahora
  responden 503, la decisión D-11 y la limitación LIM-08.

**La defensa dura 9 minutos.** El curso fija 8 minutos y 8 diapositivas. La
parte de riesgos tiene un minuto y una diapositiva más, para mostrar la matriz
completa, que el curso pide tener a la vista en esa parte, con cada riesgo antes
y después de mitigar. El autor decidió pasarse ese minuto, y `medir_guion` lo
comprueba con 9 de cada uno.
Después de la diapositiva 9, un anexo de 4 que no se presenta responde las
preguntas probables: los requerimientos y lo que se cumplió, las pruebas, el
RAG por dentro y la comparación de modelos. El guion lista esas preguntas y
dónde está cada respuesta.

**La rúbrica.** `verificacion/rubrica_gate3.py` trae los ocho criterios de la
actividad con sus pesos, el umbral de 60 puntos y los cuatro criterios que no
se compensan con el resto del puntaje. Cada criterio sale de verificadores que
ya existían: ninguno se escribió para el Gate. Dos cosas no las puede
comprobar un programa y las confirma el evaluador: que el docente aprobó el
video en vez de la demo en vivo (NC-3) y que el corpus no tenga datos de
personas ni de empresas (parte de NC-4).

**La demo.** Con la aprobación del docente, la demo se muestra en un video.
`python -m verificacion.ensayo_demo` comprueba los siete pasos contra una copia
del servicio (8 de 8, 114 segundos de los 120 que caben) y deja el respaldo.
El video se grabó el 18 de diciembre sobre la solución en contenedores, con
`gemini-3.5-flash` y razonamiento low (D-11): el paso 1 con `curl` a la API,
los pasos 2 a 6 en una sola conversación de la página web y el 7 con el ensayo,
que repite la demo sin internet con el simulado y levanta una copia sin clave.
Con Gemini, la pregunta de la renta recibe «No encuentro», así que el paso 6 del
video muestra otra limitación: «una pila de cajas» recibe el estado de las pilas
(LIM-04). El ensayo y el respaldo conservan la de la renta, que es del simulado
(LIM-05). Los comandos se ejecutan de verdad mientras se graba, y antes de
seguir se comprueba que cada respuesta de Gemini diga lo que se narra. Lo que
se dice va en una banda bajo cada paso. El video también está en YouTube, como
no listado: https://youtu.be/Te7p_1F3DRs. El README lo muestra con una portada
que lo abre, los siete pasos con su minuto y tres capturas de la página.

**La página, el video y la presentación, con la marca de LeyREP.** La página de consultas se rediseñó con los colores y el logo de leyrep.cl, que
LeyREP autorizó, y pasó a ser un chat (RF-06): cada cita lleva a su fuente, y
las fuentes se pliegan bajo cada respuesta ([diseño](diseno_interfaz.md)).
RF-06 es deseable y entró antes de que el verificador apruebe, a pedido del
autor; los escenarios de la ejecución consultan la API, no la página. La ruta
`/preguntar` y lo que la API responde a una consulta sobre las normas no
cambiaron; un saludo o un pedido de ayuda recibe ahora una presentación fija,
sin modelo ni citas. El video y las capturas de la presentación se hicieron
después, sobre esa página y con Gemini.

**El resultado: no aprueba, por un criterio no compensable.** La ejecución
completa da 4 de 5: se cumplen 26 de los 28 escenarios, y con el modelo
simulado fallan E-09 (la multa de quien no cumple las metas) y E-16 (las
bolsas plásticas, que regula otra ley). La ejecución es una de las fuentes de
NC-1, y un no compensable que falla no se compensa con el resto del puntaje:
el informe dice NO APRUEBA aunque el puntaje pase el umbral. No se cambió la
rúbrica ni el verificador para que el resultado cambie. La
[bitácora de ajustes](bitacora_ajustes.md) proponía repetir los 28 escenarios
con Gemini. Se probó el 18 de diciembre dentro de los contenedores, con el
modelo de la demo: 25 de 28, uno menos que con el simulado. Gemini se abstiene
con las bolsas plásticas (E-16), pero la búsqueda tampoco trae el artículo 40 a
la pregunta de la multa (E-09). Cambiar de modelo no habría cambiado el
resultado.

**Fallos provocados**, cada uno en una copia del repositorio, con
`python -m verificacion.verificar_gate3` sin Docker:

| Qué se provoca en la copia | Qué dice el verificador |
| --- | --- |
| Una clave de Gemini falsa pegada en `docs/nota_suelta.md` (no compensable) | `FALLA secretos -> 4 de 5: SEC-1 archivos sin secretos -> 2 hallazgos`, con la clave enmascarada; bajan C4 y C6 y el puntaje queda en 97,6, pero `FALLA NC-4 ... -> falla secretos` y `Resultado: NO APRUEBA` |
| La ruta `/consultas` renombrada a `/consulta` (no compensable) | Fallan la prueba en frío, la demo, el respaldo, las mitigaciones, el servicio, la referencia de la API, 29 pruebas, la matriz, los riesgos, el README y el guion. Puntaje 59,3, bajo el umbral; `FALLA NC-1 ... -> falla frio, demo`, `FALLA NC-2 ... -> falla servicio` y `Resultado: NO APRUEBA` |
| Una respuesta del respaldo de la demo cambiada a mano (compensable) | `FALLA respaldo -> 8 de 9: docs/demo_respaldo.md está desactualizado`; C8 baja a 9,6 y el puntaje a 99,6; los no compensables pasan y, sin Docker, `Resultado: PROVISIONAL` |
| Sin `docs/presentacion.pdf` | `FALTA Presentación ejecutiva -> docs/presentacion.pdf` y `1 de 5 entregables incompletos: no hay nada que evaluar`; termina con 1 sin ejecutar ningún verificador |

El segundo fallo encontró un defecto del verificador: 59,3 puntos se
imprimían como nota 4,0, que se lee como aprobado aunque el puntaje no llegue
al umbral. La nota bajo el umbral ahora se trunca a un decimal (3,9), con su
prueba en `tests/parciales/test_gate3.py`. No cambia ninguna decisión: el
resultado sale del puntaje y de los no compensables, no de la nota.

**Lo que el informe no demuestra**, y dice: que la presentación y el video
digan lo correcto (de ellos solo comprueba que existen; lo que se dice se mide
en el guion), que el tiempo de la demo sea el de una persona y lo que solo
confirma el evaluador.

**Los próximos pasos** van en la presentación y en
[proximos_pasos.md](proximos_pasos.md): una v2 que junta lo que este prototipo
probó con el asistente de WhatsApp y el chat de leyrep.cl que LeyREP ya tiene.

**Después de la entrega: el README para la docencia.** El README se ordenó
para que lo lea quien evalúa: un índice con sus secciones numeradas, en tres
grupos (conocer el proyecto, usarlo y revisarlo); el estado con la tabla de
entregables y el resultado del verificador; y el diagrama de arquitectura junto
a lo que hace la API. Corrige tres cosas que ya
no eran ciertas: el paso de la página en «Cómo comprobar que funciona», que
venía de antes del chat; la fuente de la página, que es Atkinson Hyperlegible
Next; y que el informe del Gate dijera cómo cerrar NC-1, que no lo dice.
`verificar_entrega` reconoce ahora un título numerado («## 9. Cómo arrancar»)
como su sección, con dos pruebas nuevas; por ellas el guion y la presentación
dicen 357 pruebas. Como el README cambió fuera de `docs/`, la ejecución se
volvió a registrar y el informe del Gate se escribió de nuevo sobre ese commit.
En un segundo commit, los próximos pasos, que estaban al final del estado y no
aparecían en el índice, pasaron a una sección propia, la 6; el README quedó con
17 secciones, y la evidencia se registró otra vez. La etiqueta `gate-3` se movió
al último commit de evidencia, para que quien la abra vea este README.
