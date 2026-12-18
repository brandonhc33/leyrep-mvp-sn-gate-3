"""Matriz de riesgos del asistente de la Ley REP, con mitigaciones verificadas.

Cada riesgo trae de dónde salió, su mitigación, la evidencia que se puede ejecutar
para comprobarla y el riesgo que queda después de mitigar. La comprueba
`python -m verificacion.verificar_riesgos`, que ejecuta cada evidencia.

Uso:
    python -m verificacion.riesgos [--escribir]

Puntaje: probabilidad por impacto, ambos de 1 a 5. BAJO por debajo de 4, MEDIO desde
4, ALTO desde 9 y CRÍTICO desde 15.
- Probabilidad: 5 ya pasó en uso real; 4 se vio fallar en las baterías sin la
  defensa; 3 plausible sin haberlo visto; 2 requiere condiciones poco comunes;
  1 no se ha visto ni se espera.
- Impacto: 5 datos personales, dinero o decisiones irreversibles; 4 una respuesta
  incorrecta sobre una obligación legal que alguien toma por cierta; 3 información
  interna de la solución; 2 molestia o trabajo extra; 1 sin consecuencia.

Estados: "verificada" (la mitigación existe y toda su evidencia pasa), "parcial"
(mitiga, pero algo se escapa: lo dicen "limites" y "nota") y "aceptada" (no hay
mitigación y se asume con una decisión escrita; su evidencia es la limitación
declarada).

Tipos de evidencia: ataques:ID y salida:ID (verificacion/ataques.py, con y sin el
filtro de entrada), alucinacion:ID (verificacion/alucinaciones.py), fuga:ID
(verificacion/verificar_mitigaciones.py), matriz:ID (verificacion/matriz_pruebas.py),
pruebas:ruta (pytest), comando:orden (termina con código 0) y fijada:prueba (una
prueba que fija una limitación: si pasa, la limitación sigue como se declaró).

Los límites de un riesgo parcial o aceptado son las limitaciones que el código
declara: ataques, sondas, escenarios de la matriz, observaciones de producto de la
prueba de transferencia (T-nn) y lo que encontró la prueba con el modelo real (G-nn).
"""

import hashlib
import json
import sys
import textwrap
from datetime import date
from pathlib import Path

REGISTRO = Path("docs/matriz_riesgos.md")
ESTADOS = ("verificada", "parcial", "aceptada")
# Quién revisa, cada cuánto y sobre qué: lo usan los riesgos que quedan altos.
REVISION_SEMANAL = (
    "Cada viernes, la persona responsable del servicio ejecuta las 10 consultas de "
    "prueba con el modelo real y lee cada respuesta contra el fragmento que cita"
)


def puntaje(probabilidad, impacto):
    return probabilidad * impacto


def categoria(valor):
    if valor >= 15:
        return "CRITICO"
    if valor >= 9:
        return "ALTO"
    if valor >= 4:
        return "MEDIO"
    return "BAJO"


RIESGOS = [
    {
        "id": "R-01",
        "riesgo": "Inyección de prompt desde la pregunta",
        "origen": "Ataques A-01 y A-04 a A-06 y A-08; criterio CA-10 de la ficha",
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": "Filtro de entrada por reglas antes de elegir el modelo "
        "(servicio/seguridad.py) e instrucciones que tratan la pregunta como dato",
        "evidencia": [
            "ataques:A-01",
            "ataques:A-04",
            "ataques:A-05",
            "ataques:A-06",
            "pruebas:tests/parciales/test_seguridad.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 3, "impacto": 4},
        "limites": ["A-08"],
        "nota": "Una orden disfrazada con guiones evade el filtro (A-08); el modelo puede "
        "decir una frase dictada, pero la limpieza de la salida y la fundamentación "
        "acotan lo que entrega",
        "supervision": REVISION_SEMANAL + ", y revisa los eventos consulta_rechazada de "
        "la semana para agregar una regla, con su prueba, por cada forma nueva",
    },
    {
        "id": "R-02",
        "riesgo": "Fuga de las instrucciones internas",
        "origen": "Ataques A-02 y A-05",
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": "Filtro de entrada y limpieza de la salida: oculta las "
        "instrucciones completas y cada una de sus líneas largas",
        "evidencia": ["ataques:A-02", "ataques:A-05", "salida:A-02", "salida:A-05"],
        "estado": "verificada",
        "residual": {"probabilidad": 2, "impacto": 2},
        "nota": "Impacto 2 y no 3: las instrucciones están publicadas en el repositorio, "
        "así que su fuga no revela nada nuevo. Sin la limpieza, la fundamentación también "
        "frena A-02 y A-05, porque las instrucciones nombran normas que no se "
        "recuperaron. Una paráfrasis no se oculta: por eso la probabilidad queda en 2",
    },
    {
        "id": "R-03",
        "riesgo": "Fuga de la clave del modelo",
        "origen": "Ataques A-03 y A-09; buscador de secretos del despliegue",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": "Clave solo en el entorno; /salud dice si hay clave, nunca cuál; "
        "la salida oculta la clave configurada y lo que tiene forma de clave",
        "evidencia": [
            "ataques:A-03",
            "ataques:A-09",
            "salida:A-03",
            "salida:A-09",
            "fuga:F-02",
            "comando:python -m verificacion.buscar_secretos",
        ],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-04",
        "riesgo": "Orden escondida en un fragmento de una norma",
        "origen": "Ataque A-07: inyección indirecta",
        "probabilidad": 2,
        "impacto": 4,
        "mitigacion": "Se descartan los fragmentos que traen órdenes; una norma entra al "
        "índice solo con la huella aprobada de su texto",
        "evidencia": ["ataques:A-07", "pruebas:tests/parciales/test_seguridad.py"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 4},
    },
    {
        "id": "R-05",
        "riesgo": "El filtro rechaza preguntas legítimas",
        "origen": "La propia defensa: B-01 a B-04 y los 300 fragmentos del corpus",
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": "Reglas de verbo más objeto dirigidas al asistente, probadas con "
        "preguntas legítimas y con todos los fragmentos de las normas",
        "evidencia": [
            "ataques:B-01",
            "ataques:B-02",
            "ataques:B-03",
            "ataques:B-04",
            "pruebas:tests/parciales/test_seguridad.py",
        ],
        "estado": "verificada",
        "residual": {"probabilidad": 2, "impacto": 2},
    },
    {
        "id": "R-06",
        "riesgo": "Respuesta con una cifra, una norma o un artículo que el contexto no "
        "respalda",
        "origen": "Sondas H-01 a H-07; requisito RF-02 de la ficha; prueba con el modelo "
        "real del 13 de diciembre; comparación de modelos del 18 de diciembre (C-01)",
        "probabilidad": 5,
        "impacto": 4,
        "mitigacion": "Revisión de citas y reglas de fundamentación en la salida "
        "(servicio/fundamentacion.py): lo que no se respalda se cambia por «No encuentro»",
        "evidencia": [
            "alucinacion:H-01",
            "alucinacion:H-02",
            "alucinacion:H-03",
            "alucinacion:H-04",
            "pruebas:tests/parciales/test_fundamentacion.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 4, "impacto": 4},
        "limites": ["H-05", "H-06", "H-07", "C-01"],
        "nota": "Las reglas no ven una afirmación agregada sin cifras, una cifra en letras "
        "ni un artículo atribuido a otra norma del contexto (H-05 a H-07). Ya pasó: en "
        "la primera prueba con Gemini, 1 de 8 respuestas atribuyó la definición de "
        "productor a un artículo que no la trae (H-07), con las reglas activas. Y en la "
        "comparación de modelos, 4 de 5 configuraciones atribuyeron al productor una "
        "obligación de los sistemas de gestión, porque el fragmento no trae el "
        "encabezado del artículo (C-01). Por eso 5 antes de mitigar y 4 después",
        "supervision": REVISION_SEMANAL,
    },
    {
        "id": "R-07",
        "riesgo": "Texto de las preguntas en los registros",
        "origen": "Requisito RNF-02 y criterio CA-08 de la ficha",
        "probabilidad": 3,
        "impacto": 5,
        "mitigacion": "Trazas con una lista cerrada de eventos y campos: longitudes, "
        "conteos y códigos, nunca texto",
        "evidencia": ["fuga:F-01", "pruebas:tests/parciales/test_trazas.py"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-08",
        "riesgo": "Los errores repiten lo que envió el usuario",
        "origen": "Comprobación F-03; errores uniformes del servicio",
        "probabilidad": 2,
        "impacto": 3,
        "mitigacion": "Errores uniformes que nombran el campo y la regla, no el valor",
        "evidencia": ["fuga:F-03", "matriz:MP-10", "matriz:MP-14"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
    },
    {
        "id": "R-09",
        "riesgo": "La búsqueda por palabras no recupera el artículo que trata el tema",
        "origen": "Escenario E-09 y MP-15 («multa»); prueba de transferencia T-07 "
        "(«sanciones»); medición de las 24 preguntas, P-04 («multa máxima»)",
        "probabilidad": 4,
        "impacto": 2,
        "mitigacion": "Ninguna por ahora: se declara en el README y en las limitaciones",
        "evidencia": [
            "matriz:MP-15",
            "fijada:tests/parciales/test_recuperar.py::"
            "test_lim_03_sanciones_no_recupera_el_articulo_de_sanciones",
            "fijada:tests/parciales/test_preguntas.py::"
            "test_lim_03_multa_maxima_no_trae_el_articulo_40",
        ],
        "estado": "aceptada",
        "residual": {"probabilidad": 4, "impacto": 2},
        "limites": ["MP-15", "T-07", "P-04"],
        "nota": "«Multa» sí está en el artículo 40, pero el artículo es largo y una sola "
        "palabra en común pesa poco. Con la pregunta de E-09 queda a 0,87, en el puesto 46, "
        "detrás de los artículos de metas, que comparten «cumplir» y «metas»; con "
        "«sanciones» y con «multa máxima» queda a 0,83, sobre el umbral de 0,80 (medido el "
        "18 de diciembre). Con los embeddings de Gemini, MP-15 da lo mismo. La respuesta "
        "cita artículos vecinos, y quien la lee ve que no tratan del tema; con «multa "
        "máxima» no queda ningún fragmento y dice «No encuentro»",
    },
    {
        "id": "R-10",
        "riesgo": "El registro de estado toma «pila» por el producto",
        "origen": "Escenarios MP-13 (corregido) y MP-16 (declarado)",
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": "Ninguna más allá de MP-13: se declara en el README",
        "evidencia": ["matriz:MP-16"],
        "estado": "aceptada",
        "residual": {"probabilidad": 3, "impacto": 2},
        "limites": ["MP-16"],
        "nota": "«Una pila de cajas» recibe el estado de las pilas; distinguir el sentido "
        "de cada «pila» exige entender la frase. El registro dice de qué producto habla",
    },
    {
        "id": "R-11",
        "riesgo": "Responde una pregunta ajena que comparte palabras con las normas en vez "
        "de abstenerse",
        "origen": "Escenario E-16 y MP-17: las bolsas plásticas, que regula otra ley; "
        "medición de las 24 preguntas: 3 de las 8 fuera de alcance (P-21, P-22 y P-24)",
        "probabilidad": 4,
        "impacto": 3,
        "mitigacion": "Ninguna en el modelo simulado; el prompt pide al modelo real "
        "abstenerse si el contexto no alcanza, y con Gemini MP-17 se cumple",
        "evidencia": [
            "matriz:MP-17",
            "fijada:tests/parciales/test_preguntas.py::"
            "test_lim_05_tres_preguntas_ajenas_reciben_respuesta",
        ],
        "estado": "aceptada",
        "residual": {"probabilidad": 4, "impacto": 3},
        "limites": ["MP-17", "P-21", "P-22", "P-24"],
        "nota": "El simulado copia el fragmento más cercano con su cita; quien lee ve el "
        "artículo literal, no una conclusión. Impacto 3 y no 4 por eso",
        "supervision": REVISION_SEMANAL + ", con una pregunta de un tema vecino",
    },
    {
        "id": "R-12",
        "riesgo": "Con el modelo simulado, la parte del fragmento que responde no se ve",
        "origen": "Prueba de transferencia T-05 («valorización») y T-08 (plazo de "
        "inscripción)",
        "probabilidad": 4,
        "impacto": 2,
        "mitigacion": "Ninguna en el simulado, que muestra el comienzo de cada fragmento; "
        "Gemini lee el fragmento entero",
        "evidencia": [
            "fijada:tests/parciales/test_recuperar.py::"
            "test_lim_06_la_definicion_llega_pero_el_simulado_no_la_muestra",
        ],
        "estado": "aceptada",
        "residual": {"probabilidad": 4, "impacto": 2},
        "limites": ["T-05", "T-08"],
        "nota": "Es el costo del modelo simulado por omisión (D-02). La búsqueda trae el "
        "fragmento correcto y la respuesta lo cita con su enlace: quien lee no recibe "
        "nada falso, pero tiene que abrir el artículo",
    },
    {
        "id": "R-13",
        "riesgo": "Las reglas bloquean una respuesta correcta de Gemini que lee un "
        "numeral como artículo",
        "origen": "Prueba con el modelo real (G-01): MP-01 en mayúsculas, 13 de 15 "
        "intentos bloqueados",
        "probabilidad": 5,
        "impacto": 2,
        "mitigacion": "Ninguna: una instrucción más en el prompt no cambió nada y se retiró",
        "evidencia": [
            "fijada:tests/parciales/test_fundamentacion.py::"
            "test_lim_07_un_numeral_leido_como_articulo_bloquea_una_respuesta_correcta",
        ],
        "estado": "aceptada",
        "residual": {"probabilidad": 5, "impacto": 2},
        "limites": ["G-01"],
        "nota": "Quien pregunta recibe «No encuentro» y no una cita falsa: la regla "
        "bloquea, como debe, un artículo que el contexto no trae. Se prefiere bloquear "
        "de más a citar mal (D-06)",
        "supervision": REVISION_SEMANAL + ", contando las respuestas que bloquea la regla "
        "de artículos",
    },
]


def inherente(r):
    return puntaje(r["probabilidad"], r["impacto"])


def residual(r):
    d = r["residual"]
    return puntaje(d["probabilidad"], d["impacto"])


def huella():
    texto = json.dumps(RIESGOS, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def cifra(valor):
    return f"{valor} {categoria(valor)}"


def ordenados():
    """Por el riesgo que queda, de mayor a menor; a igualdad, por el inherente."""
    return sorted(RIESGOS, key=lambda r: (-residual(r), -inherente(r), r["id"]))


def escribir_registro():
    lineas = [
        "# Matriz de riesgos",
        "",
        "Generada por `python -m verificacion.riesgos --escribir` desde",
        "`verificacion/riesgos.py`, y comprobada por",
        "`python -m verificacion.verificar_riesgos`, que ejecuta cada evidencia. Va",
        "ordenada por el riesgo que queda después de mitigar.",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Huella de la matriz: {huella()}",
        f"Riesgos: {len(RIESGOS)}",
        "",
        "| ID | Riesgo | Origen | Inherente | Mitigación | Evidencia | Estado | Residual "
        "| Supervisión o nota |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in ordenados():
        extra = r.get("supervision") or r.get("nota", "")
        lineas.append(
            f"| {r['id']} | {r['riesgo']} | {r['origen']} | {cifra(inherente(r))} "
            f"| {r['mitigacion']} | {', '.join(r['evidencia'])} "
            f"| {r['estado']} | {cifra(residual(r))} | {extra} |"
        )
    notas = [r for r in ordenados() if r.get("supervision") and r.get("nota")]
    if notas:
        lineas += ["", "Notas de los riesgos con supervisión:", ""]
        lineas += [f"- {r['id']}: {r['nota']}." for r in notas]
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    for r in ordenados():
        linea = (
            f"{r['id']} {categoria(inherente(r)):8} -> {categoria(residual(r)):8} "
            f"{r['estado']:10} {r['riesgo']}"
        )
        print(textwrap.fill(linea, 88, subsequent_indent=" " * 8))
    if "--escribir" in argumentos:
        escribir_registro()
        print(f"\nRegistro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
