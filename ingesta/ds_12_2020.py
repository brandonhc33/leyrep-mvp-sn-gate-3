"""Convierte el DS 12/2020 del Diario Oficial en artículos trazables, con sus tablas.

Uso: python -m ingesta.ds_12_2020
Las cuatro tablas del PDF son imágenes: su texto viene de `tablas.json`.
"""

import argparse
import hashlib
import json
import re
from importlib.metadata import version
from pathlib import Path
from typing import Any

from ingesta import diario_oficial

CARPETA = Path(__file__).resolve().parent.parent / "datos" / "normas" / "ds_12_2020"
ARCHIVO_PDF = "DS-12-2020_DO-16-MAR-2021.pdf"
URL = "https://www.diariooficial.interior.gob.cl/publicaciones/2021/03/16/42906/01/1910141.pdf"
# Día en que se obtuvo el PDF. Es fijo para que repetir la conversión dé el mismo archivo.
FECHA_CONSULTA = "2026-11-24"
TRANSITORIOS = ("primero", "segundo", "tercero", "cuarto", "quinto", "sexto")
ARTICULO = re.compile(rf"^Artículo (\d+|{'|'.join(TRANSITORIOS)})º?\. ")


def convertir(carpeta: Path = CARPETA, destino: Path | None = None) -> dict[str, Any]:
    destino = destino or carpeta
    pdf = carpeta / ARCHIVO_PDF
    paginas = diario_oficial.leer_pdf(pdf)
    portada = " ".join(texto for _, _, texto in paginas[0])
    if "CVE 1910141" not in portada or "Núm. 12.- Santiago, 8 de junio de 2020" not in portada:
        raise ValueError("El PDF debe ser el DS 12/2020 del Diario Oficial, CVE 1910141.")
    tablas = json.loads((carpeta / "tablas.json").read_text(encoding="utf-8"))["tablas"]
    parrafos = diario_oficial.reunir_parrafos(diario_oficial.leer_lineas(paginas))
    articulos = diario_oficial.separar_articulos(parrafos, ARTICULO, TRANSITORIOS, tablas)
    esperados = [f"articulo-{n}" for n in range(1, 48)] + [f"transitorio-{n}" for n in TRANSITORIOS]
    if [a["id"] for a in articulos] != esperados:
        raise ValueError("La extracción no conservó los 47 artículos y seis transitorios.")

    texto = diario_oficial.texto_corrido(parrafos)
    sha256_pdf = hashlib.sha256(pdf.read_bytes()).hexdigest()
    datos = {
        "documento": "DS 12/2020",
        "titulo": "Establece metas de recolección y valorización y otras obligaciones asociadas "
        "de envases y embalajes",
        "fecha_publicacion": "2021-03-16",
        "version_documento": "2021-03-16",
        "fecha_extraccion": FECHA_CONSULTA,
        "archivo_pdf": ARCHIVO_PDF,
        "sha256_pdf": sha256_pdf,
        "sha256_texto": hashlib.sha256(texto.encode("utf-8")).hexdigest(),
        "sha256_tablas": hashlib.sha256((carpeta / "tablas.json").read_bytes()).hexdigest(),
        "paginas": len(paginas),
        "extractor": f"PyMuPDF {version('pymupdf')}, por posición de línea",
        "tratamiento": "Párrafos reunidos, también entre páginas; sin encabezados ni pies. El TXT "
        "conserva vistos y considerandos; el JSON, solo los artículos. Las tablas de los artículos "
        "21, 23, 35 y 36 son imágenes en el PDF y se transcribieron en tablas.json.",
        "alcance": "Texto publicado el 2021-03-16. No verifica modificaciones posteriores ni "
        "incorpora interpretaciones o resoluciones relacionadas.",
        "fragmentos": [
            {
                "id_fragmento": f"ds12-{a['id']}",
                "documento": "DS 12/2020",
                "referencia": a["referencia"],
                "url": URL,
                "fecha_consulta": FECHA_CONSULTA,
                "version_documento": "2021-03-16",
                "archivo_pdf": ARCHIVO_PDF,
                "sha256_pdf": sha256_pdf,
                "paginas": a["paginas"],
                "texto": "\n\n".join(a["partes"]),
            }
            for a in articulos
        ],
    }
    destino.mkdir(parents=True, exist_ok=True)
    (destino / "ds_12_2020.txt").write_text(texto, encoding="utf-8")
    (destino / "ds_12_2020.json").write_text(
        json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return datos


def main() -> None:
    argparse.ArgumentParser(description=__doc__).parse_args()
    datos = convertir()
    print(f"Convertidas {datos['paginas']} páginas y {len(datos['fragmentos'])} artículos.")


if __name__ == "__main__":
    main()
