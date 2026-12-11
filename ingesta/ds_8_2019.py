"""Convierte el DS 8/2019 del Diario Oficial (neumáticos) en artículos trazables.

Uso: python -m ingesta.ds_8_2019
El PDF no trae tablas ni imágenes con contenido: las metas van como texto.
"""

import argparse
import hashlib
import json
import re
from importlib.metadata import version
from pathlib import Path
from typing import Any

from ingesta import diario_oficial

CARPETA = Path(__file__).resolve().parent.parent / "datos" / "normas" / "ds_8_2019"
ARCHIVO_PDF = "DS-8-2019_DO-20-ENE-2021.pdf"
URL = "https://www.diariooficial.interior.gob.cl/publicaciones/2021/01/20/42859/01/1881886.pdf"
# Día en que se obtuvo el PDF. Es fijo para que repetir la conversión dé el mismo archivo.
FECHA_CONSULTA = "2026-12-04"
TRANSITORIOS = ("primero", "segundo", "tercero", "cuarto", "quinto")
# El PDF escribe «Artículo 1º.», «Artículo 8°.», «Artículo 10.» y «Artículo 19 .».
ARTICULO = re.compile(rf"^Artículo (\d+|{'|'.join(TRANSITORIOS)}) ?[º°]?\. ")


def convertir(carpeta: Path = CARPETA, destino: Path | None = None) -> dict[str, Any]:
    destino = destino or carpeta
    pdf = carpeta / ARCHIVO_PDF
    paginas = diario_oficial.leer_pdf(pdf)
    portada = " ".join(texto for _, _, texto in paginas[0])
    if "CVE 1881886" not in portada or "Núm. 8.- Santiago, 28 de mayo de 2019" not in portada:
        raise ValueError("El PDF debe ser el DS 8/2019 del Diario Oficial, CVE 1881886.")
    parrafos = diario_oficial.reunir_parrafos(diario_oficial.leer_lineas(paginas))
    articulos = diario_oficial.separar_articulos(parrafos, ARTICULO, TRANSITORIOS)
    esperados = [f"articulo-{n}" for n in range(1, 35)] + [f"transitorio-{n}" for n in TRANSITORIOS]
    if [a["id"] for a in articulos] != esperados:
        raise ValueError("La extracción no conservó los 34 artículos y cinco transitorios.")

    texto = diario_oficial.texto_corrido(parrafos)
    sha256_pdf = hashlib.sha256(pdf.read_bytes()).hexdigest()
    datos = {
        "documento": "DS 8/2019",
        "titulo": "Establece metas de recolección y valorización y otras obligaciones asociadas "
        "de neumáticos",
        "fecha_publicacion": "2021-01-20",
        "version_documento": "2021-01-20",
        "fecha_extraccion": FECHA_CONSULTA,
        "archivo_pdf": ARCHIVO_PDF,
        "sha256_pdf": sha256_pdf,
        "sha256_texto": hashlib.sha256(texto.encode("utf-8")).hexdigest(),
        "paginas": len(paginas),
        "extractor": f"PyMuPDF {version('pymupdf')}, por posición de línea",
        "tratamiento": "Párrafos reunidos, también entre páginas; sin encabezados ni pies. El TXT "
        "conserva vistos, considerandos y la toma de razón con alcances de la Contraloría; el "
        "JSON, solo los artículos. Los subíndices de las fórmulas de los artículos 18 y 24 y del "
        "artículo primero transitorio quedan en la misma línea, como los entrega el PDF.",
        "alcance": "Texto publicado el 2021-01-20. No verifica modificaciones posteriores ni "
        "incorpora interpretaciones o resoluciones relacionadas. El alcance de la Contraloría "
        "sobre el inciso segundo del artículo 28 no está en el JSON.",
        "fragmentos": [
            {
                "id_fragmento": f"ds8-{a['id']}",
                "documento": "DS 8/2019",
                "referencia": a["referencia"],
                "url": URL,
                "fecha_consulta": FECHA_CONSULTA,
                "version_documento": "2021-01-20",
                "archivo_pdf": ARCHIVO_PDF,
                "sha256_pdf": sha256_pdf,
                "paginas": a["paginas"],
                "texto": "\n\n".join(a["partes"]),
            }
            for a in articulos
        ],
    }
    destino.mkdir(parents=True, exist_ok=True)
    (destino / "ds_8_2019.txt").write_text(texto, encoding="utf-8")
    (destino / "ds_8_2019.json").write_text(
        json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return datos


def main() -> None:
    argparse.ArgumentParser(description=__doc__).parse_args()
    datos = convertir()
    print(f"Convertidas {datos['paginas']} páginas y {len(datos['fragmentos'])} artículos.")


if __name__ == "__main__":
    main()
