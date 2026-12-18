# Informe del Gate 3

Lo escribe `python -m verificacion.verificar_gate3 --escribir`; con `--con-docker`
entra también lo que vive en los contenedores.

- Fecha: 2026-12-17
- Modo: sin Docker
- Commit evaluado: ce51b62 (con código sin guardar: README.md, interfaz/pagina.html, tests/parciales/test_ensayo_demo.py)
- Huella de la evidencia: 1eb307fb89f0
- Puntaje: 100.0 de 100 (umbral 60)
- Nota: 7.0 (escala 1 a 7; 60 puntos dan 4.0)
- Resultado: PROVISIONAL (faltan las comprobaciones con Docker: stack, ejecucion, registro)

## Criterios

| ID | Criterio | Peso | Puntos | Evidencia |
| --- | --- | --- | --- | --- |
| C1 | Problema, requerimientos y arquitectura | 10 | 10.0 | ficha 1/1, decisiones 7/7 |
| C2 | Funcionamiento end-to-end | 25 | 25.0 | frio 5/5, demo 8/8 |
| C3 | Integración IA, orquestación y RAG | 15 | 15.0 | mitigaciones 23/23, ia 67/67 |
| C4 | Backend FastAPI y Docker | 15 | 15.0 | servicio 7/7, api_md 1/1, dockerfile 7/7, compose 7/7 |
| C5 | QA, pruebas y evaluación de calidad | 10 | 10.0 | pytest 315/315, matriz 6/6, parciales 5/5 |
| C6 | Seguridad, riesgos y trazabilidad | 10 | 10.0 | riesgos 6/6, secretos 5/5 |
| C7 | Documentación técnica | 5 | 5.0 | readme 8/8, transferencia 6/6 |
| C8 | Demo y defensa técnica | 10 | 10.0 | guion 9/9, demo 8/8, respaldo 8/8 |

## No compensables

| ID | Criterio | Estado |
| --- | --- | --- |
| NC-1 | La solución se ejecuta de punta a punta en el entorno contenerizado | cumple |
| NC-2 | El servicio expone endpoints funcionales y validados | cumple |
| NC-3 | La demo se ejecuta en vivo sobre la solución construida, no sobre material grabado | lo confirma el evaluador |
| NC-4 | Sin credenciales ni datos reales en el repositorio ni en el corpus | cumple |

## Lo que confirma el evaluador

| ID | Qué confirma |
| --- | --- |
| NC-3 | Que el docente aprobó reemplazar la demo en vivo por un video grabado sobre la solución construida (docs/video_demo.mp4). |
| NC-4 | Que el corpus no tenga datos reales de personas ni de empresas: son tres normas públicas, con su procedencia en datos/README.md. |

## Entregables

| Entregable | Archivos |
| --- | --- |
| Código y contenedor | `Dockerfile`, `compose.yaml`, `servicio/main.py` |
| README técnico | `README.md` |
| Matrices de prueba y riesgo | `docs/matriz_pruebas.md`, `docs/matriz_riesgos.md` |
| Demo grabada | `verificacion/ensayo_demo.py`, `docs/demo_respaldo.md`, `docs/video_demo.mp4` |
| Presentación ejecutiva | `docs/defensa.md`, `docs/presentacion.pdf` |

## Lo que este informe no demuestra

- Que la presentación y el video digan lo correcto: de ellos solo se comprueba que existen. Lo que se dice se mide en el guion.
- Que el tiempo de la demo sea el de una persona real: es una estimación con 130 palabras por minuto y 8 segundos de teclado por paso.
- Que los criterios no compensables sean los definitivos: son una propuesta del equipo de diseño instruccional que el validador debe confirmar.
- Lo que solo confirma el evaluador (ver la sección anterior).
- Lo que viva en los contenedores, si el modo fue sin Docker.
- Lo que no está en el commit evaluado: la prueba en frío clona el repositorio y solo ve lo guardado en git.
