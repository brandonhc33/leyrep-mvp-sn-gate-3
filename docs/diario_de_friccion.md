# Diario de fricción del caso modelo

Proyecto seguido: un clon de este repositorio, en el commit `b6a5a1a`, con el
README reemplazado por el de seis líneas que propone la actividad del bloque 44:
el título, «Servicio de consulta hecho con FastAPI.», `docker compose up` y
«Abrir http://localhost:8000/docs». Cada fila es un momento en que hubo que
detenerse o adivinar.

**Quién lo siguió.** No fue una persona. El autor no tiene compañero de curso,
y quien escribió el proyecto ya sabe lo que el README omite. Lo siguió un agente
de IA (Claude Sonnet) que partió sin ningún contexto del proyecto, el 13 de
diciembre de 2026. Las instrucciones fueron las tres reglas de la actividad:
usar solo el README y lo que se ve en la carpeta, anotar cada parada y no
corregir nada. Recorrió la ruta de Python, sin Docker. La tabla es la que
devolvió, con la redacción ajustada.

**El equipo.** Python 3.12.13 y el puerto 8000 ocupado por otro programa del
autor, que no se tocó. Eso produjo la fricción 5 sin tener que simularla.

| Nº | Qué pasó | Qué faltaba | Sección |
|----|----------|-------------|---------|
| 1 | El README solo ofrece Docker. Sin él no había camino, y la ruta de Python se dedujo del Dockerfile y de los archivos de requisitos. | Los comandos para arrancar sin contenedor, o decir que solo se admite Docker. | Cómo arrancar |
| 2 | No se sabía qué versión de Python hacía falta. Apareció en el FROM del Dockerfile (3.12), y se probó con 3.12 por suerte. | La versión de Python y las herramientas necesarias. | Requisitos |
| 3 | Hay `requirements.txt` y `requirements-dev.txt`, y nada dice cuál instalar. Se eligió el de desarrollo por pytest, que también instala las librerías de la ingesta. | Qué archivo instalar para el servicio y cuál para las pruebas. | Instalación |
| 4 | El README no menciona las pruebas. El comando se dedujo de `pyproject.toml` y de la carpeta `tests/`, sin saber si necesitaban red, clave o el servicio arriba. | El comando de pruebas, qué debe verse y qué no necesitan. | Pruebas |
| 5 | El puerto 8000 estaba ocupado y uvicorn falló con «address already in use». Además, un curl a ese puerto respondió «Not Found» desde el otro programa, lo que pudo pasar por un éxito. | Cómo cambiar el puerto sin Docker y comprobar con /salud que responde este servicio. | Problemas frecuentes |
| 6 | El README manda a /docs, pero no dice qué operaciones hay ni qué cuerpo espera cada una. Se averiguó leyendo /openapi.json, y así apareció /estado/{producto}. | Las operaciones con un ejemplo de petición que se pueda copiar. | Cómo comprobar |
| 7 | /estado/neumaticos respondió «no_encontrado». Los identificadores válidos solo estaban en `datos/estado_productos.json`. | La lista de identificadores de producto. | Cómo comprobar |
| 8 | No había forma documentada de saber si el servicio quedó bien: /salud solo aparecía en el Dockerfile y en el OpenAPI, y no había una consulta de ejemplo con su resultado. | Un comando de comprobación y la salida esperada. | Cómo comprobar |
| 9 | La respuesta era una unión de fragmentos de la ley, no una explicación, y parecía un error. Que el modelo es simulado se supo por `.env.example` y por un campo de /salud. La negativa ante una pregunta ajena tampoco estaba descrita. | Que por omisión responde un modelo simulado, cómo se ve su respuesta y que la negativa es lo esperado. | Limitaciones |
| 10 | Las variables solo estaban en `.env.example` y en `servicio/config.py`. Hubo que deducir cuál es secreta, que todas son opcionales y qué pasa con el modelo real y sin clave. | Cada variable con su valor por omisión, si es secreta y qué pasa sin configurar. | Configuración |
| 11 | No se explica por qué el servicio es así: qué modelo responde, por qué hay uno simulado y por qué el respaldo está apagado. Se encontró en la ficha de diseño, buscando con grep. | Las decisiones, con su motivo, y el enlace a la ficha. | Decisiones |
| 12 | No se sabía para qué sirven `verificacion/`, `ingesta/`, `interfaz/` y `datos/`, ni si la interfaz web hacía falta. | Un mapa breve de las carpetas. | Estructura |
| 13 | No se sabía si había que construir el índice antes de arrancar, porque el Dockerfile lo hace. Se probó sin hacerlo y funcionó, sin saber por qué. | Si el índice se construye solo al arrancar. | Cómo arrancar |
| 14 | El README no dice cómo detener el servicio sin Docker. El agente lo había lanzado en segundo plano y tuvo que guardar el número de proceso. | Cómo detenerlo con y sin Docker. | Cómo arrancar |

## Lo que se ve en la tabla

- Las secciones con más fricciones son Cómo comprobar y Cómo arrancar, con
  tres cada una. Todas vienen de lo mismo: el README de seis líneas no tenía la
  ruta sin Docker ni una forma de comprobar el resultado.
- La que habría hecho abandonar es la 1, según el agente, y después la 5: con
  otro programa en el puerto, un «Not Found» parece una respuesta del servicio.
- El agente estimó unos 25 minutos perdidos por las fricciones, sin contar la
  instalación de dependencias.
- No hubo fricción de Descripción: el agente puso las operaciones (fricciones
  6 a 8) en Cómo comprobar, donde las buscó.

## Cómo se cuenta

```bash
python -m verificacion.contar_friccion
python -m verificacion.contar_friccion --readme README.md
```

El segundo comando termina con código 1 si al README le falta alguna de las
secciones que pide el diario.
