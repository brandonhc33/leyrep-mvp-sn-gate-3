"""Escribe docs/prueba_transferencia.md desde verificacion/transferencia.py.

Uso:
    python -m verificacion.registrar_transferencia            # resumen
    python -m verificacion.registrar_transferencia --escribir # y el registro

Se ejecuta desde la raíz del repositorio. El registro lleva una huella de los datos:
si cambian y no se regenera, verificar_transferencia lo nota.

Adaptado de la actividad del bloque 45.
"""

import hashlib
import json
import sys
from pathlib import Path

from verificacion import transferencia as t

REGISTRO = Path("docs/prueba_transferencia.md")


def huella():
    datos = {"lector": t.LECTOR, "pasadas": t.PASADAS, "observaciones": t.OBSERVACIONES}
    texto = json.dumps(datos, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]


def minutos(pasada):
    return f"{pasada['segundos'] / 60:.1f}".replace(".", ",")


def cumple(pasada):
    return (
        pasada["llego_a_respuesta"]
        and pasada["segundos"] <= t.META["minutos"] * 60
        and pasada["preguntas_al_autor"] <= t.META["preguntas"]
    )


def resumen():
    lineas = []
    for p in t.PASADAS:
        veredicto = "cumple la meta" if cumple(p) else "no cumple"
        lineas.append(
            f"pasada {p['numero']}: {minutos(p)} min ({p['segundos']} s), "
            f"{p['preguntas_al_autor']} preguntas, {veredicto}"
        )
    estados = [o["estado"] for o in t.OBSERVACIONES]
    resueltas = estados.count("resuelta")
    lineas.append(
        f"{len(estados)} observaciones: {resueltas} resueltas, "
        f"{len(estados) - resueltas} declaradas"
    )
    return lineas


def celda(texto):
    """Una celda de tabla no puede llevar «|»."""
    return str(texto).replace("|", "/")


def escribir_registro():
    lineas = [
        "# Prueba de transferencia",
        "",
        "Generado por `python -m verificacion.registrar_transferencia --escribir` desde",
        "`verificacion/transferencia.py`. No se edita a mano.",
        "",
        f"Lector: {t.LECTOR}",
        f"Fecha: {t.FECHA}",
        f"Meta: llegar a la primera respuesta en {t.META['minutos']} minutos o menos "
        f"y con {t.META['preguntas']} preguntas al autor.",
        f"Huella del registro: {huella()}",
        "",
        t.COMO_SE_HIZO,
        "",
        "## Pasadas",
        "",
        "| Pasada | Documentos | Minutos hasta /salud | Preguntas al autor | Llegó a la respuesta | Resultado |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for p in t.PASADAS:
        lineas.append(
            f"| {p['numero']} | {celda(p['documentos'])} | {minutos(p)} ({p['segundos']} s) | "
            f"{p['preguntas_al_autor']} | {'sí' if p['llego_a_respuesta'] else 'no'} | "
            f"{'cumple' if cumple(p) else 'no cumple'} |"
        )
    lineas += [
        "",
        "## Observaciones",
        "",
        "| ID | Pasada | Momento | Qué pasó | Preguntó | Causa | Arreglo | Estado |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for o in t.OBSERVACIONES:
        arreglo = o["arreglo"] + (f" ({o['ref']})" if o.get("ref") else "")
        lineas.append(
            f"| {o['id']} | {o['pasada']} | {celda(o['momento'])} | {celda(o['que_paso'])} | "
            f"{'sí' if o['pregunto'] else 'no'} | {o['causa']} | {celda(arreglo)} | "
            f"{o['estado']} |"
        )
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    for linea in resumen():
        print(linea)
    if "--escribir" in argumentos:
        escribir_registro()
        print(f"registro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
