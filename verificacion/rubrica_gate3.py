"""Rúbrica del Gate 3: criterios, pesos, exigencia y lo que no se compensa.

Los pesos y la exigencia son los de la matriz de evaluación del programa: ocho
dimensiones que suman 100 y una escala de 1,0 a 7,0 con 60 % de exigencia, de modo
que 60 puntos de 100 equivalen a la nota 4,0, la mínima para aprobar. Los criterios
no compensables son una propuesta del equipo de diseño instruccional que el
validador debe confirmar: si cambian, se cambian aquí y el verificador no se toca.

Adaptado de la actividad del bloque S2. Los criterios, los pesos, el umbral y las
fuentes de cada criterio son los del programa. Cambia lo que es de este proyecto:
las rutas de los entregables (los programas están en `verificacion/`), que la
presentación y el video de la demo también son entregables, y lo que confirma el
evaluador en NC-3 y NC-4 (ver cada uno).
"""

UMBRAL = 60

CRITERIOS = [
    {"id": "C1", "nombre": "Problema, requerimientos y arquitectura", "peso": 10,
     "fuentes": ["ficha", "decisiones"]},
    {"id": "C2", "nombre": "Funcionamiento end-to-end", "peso": 25,
     "fuentes": ["frio", "demo", "stack", "ejecucion"]},
    {"id": "C3", "nombre": "Integración IA, orquestación y RAG", "peso": 15,
     "fuentes": ["mitigaciones", "ia"]},
    {"id": "C4", "nombre": "Backend FastAPI y Docker", "peso": 15,
     "fuentes": ["servicio", "api_md", "dockerfile", "compose"]},
    {"id": "C5", "nombre": "QA, pruebas y evaluación de calidad", "peso": 10,
     "fuentes": ["pytest", "matriz", "parciales"]},
    {"id": "C6", "nombre": "Seguridad, riesgos y trazabilidad", "peso": 10,
     "fuentes": ["riesgos", "secretos", "registro"]},
    {"id": "C7", "nombre": "Documentación técnica", "peso": 5,
     "fuentes": ["readme", "transferencia"]},
    {"id": "C8", "nombre": "Demo y defensa técnica", "peso": 10,
     "fuentes": ["guion", "demo", "respaldo"]},
]

NO_COMPENSABLES = [
    {"id": "NC-1", "nombre": "La solución se ejecuta de punta a punta en el entorno contenerizado",
     "fuentes": ["frio", "demo", "stack", "ejecucion"]},
    {"id": "NC-2", "nombre": "El servicio expone endpoints funcionales y validados",
     "fuentes": ["servicio"]},
    # Con la aprobación del docente, la demo se muestra en un video grabado sobre la
    # solución construida. Ningún programa puede confirmar esa aprobación.
    {"id": "NC-3", "nombre": "La demo se ejecuta en vivo sobre la solución construida, "
     "no sobre material grabado",
     "fuentes": [],
     "evaluador": "Que el docente aprobó reemplazar la demo en vivo por un video grabado "
     "sobre la solución construida (docs/video_demo.mp4)."},
    # El corpus no es simulado: son tres normas públicas, sin datos de personas ni de
    # empresas. Su procedencia está en datos/README.md.
    {"id": "NC-4", "nombre": "Sin credenciales ni datos reales en el repositorio ni en el corpus",
     "fuentes": ["secretos"],
     "evaluador": "Que el corpus no tenga datos reales de personas ni de empresas: son tres "
     "normas públicas, con su procedencia en datos/README.md."},
]

ENTREGABLES = [
    ("Código y contenedor", ["Dockerfile", "compose.yaml", "servicio/main.py"]),
    ("README técnico", ["README.md"]),
    ("Matrices de prueba y riesgo", ["docs/matriz_pruebas.md", "docs/matriz_riesgos.md"]),
    ("Demo grabada", ["verificacion/ensayo_demo.py", "docs/demo_respaldo.md",
                      "docs/video_demo.mp4"]),
    ("Presentación ejecutiva", ["docs/defensa.md", "docs/presentacion.pdf"]),
]
