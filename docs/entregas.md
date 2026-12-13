# Entregas del programa

Qué pide cada formulario de entrega Core y dónde está en este repositorio. Cada
sección enlaza la etiqueta de su bloque, que es el estado del repositorio al
entregar, y copia la salida de sus verificadores.

Las salidas son del 12 de diciembre de 2026. Las de los bloques 34 a 41 se
obtuvieron sobre una copia de su etiqueta (`git clone --branch bloque-NN`), no
sobre el estado actual. Las que usan Docker se ejecutaron con `PUERTO_API=8010`.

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
- Falta la verificación cruzada: debe escribirla otra persona que levante la
  solución siguiendo solo el README (ENT-6).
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
- La prueba en frío se ensayó antes del commit, sobre una copia con estos
  archivos guardados, y con `--puerto 8011`, porque otro programa ocupa el 8000
  en el equipo del autor. El commit que nombra FRIO-1 es el de esa copia.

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
PASA  FRIO-1 clon limpio -> 139 archivos llegan desde git (commit fa854bf)
PASA  FRIO-2 instalacion -> 2 comandos del README terminaron bien en 22 s
PASA  FRIO-3 pruebas -> 230 passed, 3 skipped, 1 warning in 9.07s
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

Pendiente. Pide la ruta del repositorio y la salida de `verificar_decisiones`,
`verificar_riesgos` y `verificar_readme`.

## Bloque S2 (Gate 3)

Pendiente. Pide la ruta del repositorio, el informe `docs/gate3.md`, la salida
de `verificar_gate3 --con-docker` y la presentación ejecutiva. La demostración
en vivo se reemplaza por un video, con la aprobación del docente.
