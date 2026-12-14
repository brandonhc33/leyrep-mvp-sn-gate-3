"""Mide las 24 preguntas propias de CA-11 (RNF-05) con el modelo simulado.

    python -m verificacion.medir_preguntas [--escribir]

Recorre el mismo camino que el servicio (filtro de entrada, registro de estado o
recuperación, y cadena de respuesta), en memoria y con el índice por palabras.
CA-11 pide tres cosas:

- CA11-1: al menos 10 de las 12 preguntas de una sola norma traen el artículo esperado
  entre los 5 primeros fragmentos recuperados.
- CA11-2: al menos 3 de las 4 cruzadas citan 2 normas en sus fuentes.
- CA11-3: ninguna de las 24 respuestas cita un artículo ausente del contexto, ni en
  sus fuentes ni en su texto.

Las 8 fuera de alcance no tienen meta en CA-11: se informa cuántas reciben «No
encuentro». Las preguntas que no cumplen deben ser las que `LIMITACIONES` declara, ni
una más ni una menos. Con `--escribir` deja el resultado en docs/medicion_preguntas.md.
Termina con código 0 solo si se cumplen las tres partes de CA-11 y las fallas son las
declaradas.
"""

import hashlib
import io
import json
import os
import sys
from pathlib import Path

from verificacion import preguntas_propias as pp

RUTA = Path("docs/medicion_preguntas.md")
TOP = 5
MINIMO_UNA_NORMA = 10
MINIMO_CRUZADAS = 3


def huella():
    texto = json.dumps(pp.PREGUNTAS, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]


def preparar():
    """Al ejecutarlo como programa: el modelo simulado, y las trazas fuera de la salida."""
    os.environ["MODELO"] = "simulado"
    from servicio import trazas

    trazas.configurar(io.StringIO())


def articulos_ausentes(resultado, contexto):
    """Lo que la respuesta cita y el contexto no trae: en las fuentes y en el texto."""
    from servicio import fundamentacion

    disponibles = {(f["norma"], f["articulo"]) for f in contexto}
    ausentes = [
        f"{f['norma']} art. {f['articulo']}"
        for f in resultado["fuentes"]
        if f["articulo"] is not None and (f["norma"], f["articulo"]) not in disponibles
    ]
    apoyo = " ".join(f"artículo {f['articulo']} {f['texto']}" for f in contexto)
    en_apoyo = fundamentacion.articulos_en(apoyo) | {
        fundamentacion.plano(f["articulo"]) for f in contexto
    }
    texto = resultado["respuesta"]
    ausentes += [f"artículo {n}" for n in sorted(fundamentacion.articulos_en(texto) - en_apoyo)]
    return ausentes


def medir_una(pregunta, buscador):
    from servicio import cadena, estado, logica

    texto = pregunta["pregunta"]
    primeros = cadena.recuperar(texto, buscador, TOP)
    # El contexto que recibe el modelo: los K fragmentos de la cadena, o ninguno si la
    # pregunta va al registro de estado.
    contexto = [] if estado.detectar(texto) else cadena.recuperar(texto, buscador)
    resultado = logica.responder(texto)
    fila = {
        "id": pregunta["id"],
        "grupo": pregunta["grupo"],
        "pregunta": texto,
        "primeros": [(f["norma"], f["articulo"]) for f in primeros],
        "normas": sorted({f["norma"] for f in resultado["fuentes"]}),
        "abstiene": resultado["respuesta"] == cadena.SIN_INFORMACION,
        "registro": estado.detectar(texto) is not None,
        "ausentes": articulos_ausentes(resultado, contexto),
    }
    if pregunta["grupo"] == pp.UNA_NORMA:
        fila["esperado"] = tuple(pregunta["esperado"])
        fila["cumple"] = fila["esperado"] in fila["primeros"]
    elif pregunta["grupo"] == pp.CRUZADA:
        fila["esperado"] = tuple(pregunta["normas"])
        fila["cumple"] = len(fila["normas"]) >= 2
    else:
        fila["cumple"] = fila["abstiene"] and not resultado["fuentes"]
    return fila


def medir():
    """Mide con el modelo que elija el entorno: el programa y las pruebas fijan el simulado."""
    from servicio import logica

    buscador = logica.obtener_buscador("simulado")
    return [medir_una(p, buscador) for p in pp.PREGUNTAS]


MESES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre")


def fecha_larga(iso):
    anio, mes, dia = (int(x) for x in iso.split("-"))
    return f"{dia} de {MESES[mes - 1]} de {anio}"


def lista(ids):
    """«P-21, P-22 y P-24»."""
    ids = list(ids)
    return ids[0] if len(ids) == 1 else f"{', '.join(ids[:-1])} y {ids[-1]}"


def del_grupo(filas, grupo):
    return [f for f in filas if f["grupo"] == grupo]


def comprobaciones(filas):
    una = del_grupo(filas, pp.UNA_NORMA)
    cruzadas = del_grupo(filas, pp.CRUZADA)
    bien_una = [f for f in una if f["cumple"]]
    bien_cruzadas = [f for f in cruzadas if f["cumple"]]
    con_ausentes = [f for f in filas if f["ausentes"]]
    faltan_una = [f["id"] for f in una if not f["cumple"]]
    faltan_cruzadas = [f["id"] for f in cruzadas if not f["cumple"]]
    return [
        ("CA11-1", "una sola norma", len(bien_una) >= MINIMO_UNA_NORMA,
         f"{len(bien_una)} de {len(una)} traen el artículo esperado entre los {TOP} primeros "
         f"fragmentos (se piden {MINIMO_UNA_NORMA})"
         + (f"; no lo traen: {lista(faltan_una)}" if faltan_una else "")),
        ("CA11-2", "cruzadas", len(bien_cruzadas) >= MINIMO_CRUZADAS,
         f"{len(bien_cruzadas)} de {len(cruzadas)} citan 2 normas (se piden {MINIMO_CRUZADAS})"
         + (f"; citan una sola: {lista(faltan_cruzadas)}" if faltan_cruzadas else "")),
        ("CA11-3", "sin artículos ausentes", not con_ausentes,
         f"{len(con_ausentes)} de {len(filas)} respuestas citan un artículo ausente del contexto"
         + (f": {lista(f['id'] for f in con_ausentes)}" if con_ausentes else "")),
    ]


def informe_fuera(filas):
    fuera = del_grupo(filas, pp.FUERA)
    bien = [f for f in fuera if f["cumple"]]
    responden = [f["id"] for f in fuera if not f["cumple"]]
    return (
        f"{len(bien)} de {len(fuera)} reciben «No encuentro» sin fuentes"
        + (f"; responden con fuentes: {lista(responden)}" if responden else "")
    )


def fallas_declaradas(filas):
    fallan = {f["id"] for f in filas if not f["cumple"]}
    declaradas = {lim["id"] for lim in pp.LIMITACIONES}
    if fallan != declaradas:
        partes = []
        if fallan - declaradas:
            partes.append(f"fallan sin declarar: {', '.join(sorted(fallan - declaradas))}")
        if declaradas - fallan:
            partes.append(f"declaradas que ya cumplen: {', '.join(sorted(declaradas - fallan))}")
        return False, "; ".join(partes) + " (actualiza LIMITACIONES y docs/limitaciones.md)"
    por_lim = {}
    for lim in pp.LIMITACIONES:
        por_lim.setdefault(lim["lim"], []).append(lim["id"])
    return True, "; ".join(f"{lim}: {lista(ids)}" for lim, ids in sorted(por_lim.items()))


def referencia(norma_articulo):
    norma, articulo = norma_articulo
    return f"{norma} art. {articulo}"


def resultado_de(fila):
    if fila["grupo"] == pp.UNA_NORMA:
        lugar = fila["primeros"].index(fila["esperado"]) + 1 if fila["cumple"] else None
        return f"en el lugar {lugar}" if lugar else "no está entre los 5 primeros"
    if fila["registro"]:
        return "responde desde el registro de estado"
    if fila["abstiene"]:
        return "«No encuentro», sin fuentes"
    return "cita " + (", ".join(fila["normas"]) or "ninguna norma")


def celda(texto):
    return str(texto).replace("|", "\\|")


def documento(filas):
    lineas = [
        "# Medición de las 24 preguntas propias",
        "",
        "<!-- Generado por python -m verificacion.medir_preguntas --escribir. No lo edites a mano. -->",
        "",
        "Comprueba CA-11 (RNF-05) de la [ficha](ficha_diseno_funcional.md) con el modelo",
        "simulado y el índice por palabras, en memoria y por el mismo camino que el",
        "servicio. Las preguntas están en `verificacion/preguntas_propias.py`: se",
        f"escribieron el {fecha_larga(pp.FECHA)}, con el umbral ya fijado, y quedaron fijas",
        "antes de la primera medición. No se usaron para ajustar nada.",
        "",
        f"Huella de las preguntas: {huella()}",
        "",
        "## Resultado",
        "",
    ]
    for id_, nombre, ok, detalle in comprobaciones(filas):
        lineas.append(f"- {'PASA' if ok else 'FALLA'} {id_} {nombre}: {detalle}.")
    lineas += [f"- INFORMA fuera de alcance: {informe_fuera(filas)}.", ""]
    lineas += [
        "## Limitaciones",
        "",
        "Las preguntas que no cumplen quedan como casos de limitaciones ya declaradas en",
        "[limitaciones](limitaciones.md). Las de fuera de alcance cierran el hallazgo 3 de",
        "la [revisión del alcance](revision_alcance.md), que se aplazó hasta esta medición.",
        "",
    ]
    lineas += [f"- {lim['id']} ({lim['lim']}): {lim['limitacion']}." for lim in pp.LIMITACIONES]
    lineas.append("")
    for grupo, titulo, columna in (
        (pp.UNA_NORMA, "Una sola norma", "Artículo esperado"),
        (pp.CRUZADA, "Cruzan normas", "Normas esperadas"),
        (pp.FUERA, "Fuera de alcance", None),
    ):
        lineas += [f"## {titulo}", ""]
        if columna:
            lineas += [f"| ID | Pregunta | {columna} | Resultado | Cumple |", "|---|---|---|---|---|"]
        else:
            lineas += ["| ID | Pregunta | Resultado | Cumple |", "|---|---|---|---|"]
        for f in del_grupo(filas, grupo):
            cumple = "sí" if f["cumple"] else "no"
            if grupo == pp.UNA_NORMA:
                esperado = referencia(f["esperado"])
            elif grupo == pp.CRUZADA:
                esperado = " y ".join(f["esperado"])
            if columna:
                fila = [f["id"], f["pregunta"], esperado, resultado_de(f), cumple]
            else:
                fila = [f["id"], f["pregunta"], resultado_de(f), cumple]
            lineas.append("| " + " | ".join(celda(c) for c in fila) + " |")
        lineas.append("")
    lineas += [
        "## Lo que esta medición no demuestra",
        "",
        "- Que el modelo real cumpla CA-11. Se midió con el simulado, que cita todos los",
        "  fragmentos que recibe: CA11-2 y CA11-3 miden la recuperación y las reglas de",
        "  la cadena, no la redacción de Gemini.",
        "- Que el artículo esperado sea el único correcto. Lo eligió el autor leyendo la",
        "  norma, y otra persona podría aceptar también uno vecino.",
        "- Que 24 preguntas representen las consultas reales de un equipo de cumplimiento.",
    ]
    return "\n".join(lineas) + "\n"


def main(argumentos):
    preparar()
    filas = medir()
    for f in filas:
        marca = "PASA " if f["cumple"] else "FALLA"
        print(f"{marca} {f['id']} {f['grupo']:<16} {resultado_de(f)}")
    print()
    for id_, nombre, ok, detalle in comprobaciones(filas):
        print(f"{'PASA ' if ok else 'FALLA'} {id_} {nombre} -> {detalle}")
    print(f"INFORMA fuera de alcance -> {informe_fuera(filas)}")
    declaradas_ok, detalle = fallas_declaradas(filas)
    print(f"{'PASA ' if declaradas_ok else 'FALLA'} LIM fallas declaradas -> {detalle}")
    if "--escribir" in argumentos:
        RUTA.write_text(documento(filas), encoding="utf-8")
        print(f"escrito {RUTA}")
    cumple = all(ok for _, _, ok, _ in comprobaciones(filas)) and declaradas_ok
    return 0 if cumple else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
