"""Construye o actualiza el índice de las normas activas.

    python -m servicio.indexar                      # índice local, sin clave ni costo
    python -m servicio.indexar --huellas            # muestra la huella de cada norma disponible
    python -m servicio.indexar --embeddings gemini --confirmar-consumo
"""

import argparse
import json
import sys

from servicio import config
from servicio.normas import indice
from servicio.normas.catalogo import NORMAS
from servicio.normas.embeddings import EmbeddingsDePalabras, EmbeddingsGemini


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--embeddings", choices=["palabras", "gemini"], default="palabras")
    parser.add_argument("--huellas", action="store_true", help="Solo calcula huellas, sin índice.")
    parser.add_argument(
        "--confirmar-consumo", action="store_true", help="Acepta usar la cuota de Gemini."
    )
    args = parser.parse_args(argv)
    if args.huellas:
        resumenes = {id_norma: indice.preparar_norma(id_norma)[1] for id_norma in NORMAS}
        print(json.dumps(resumenes, ensure_ascii=False, indent=2))
        return 0
    if args.embeddings == "gemini" and not args.confirmar_consumo:
        print("Indexar con Gemini usa cuota: agrega --confirmar-consumo.", file=sys.stderr)
        return 2
    if args.embeddings == "gemini":
        config.leer_env_local()
    embeddings = EmbeddingsGemini() if args.embeddings == "gemini" else EmbeddingsDePalabras()
    try:
        resultado = indice.actualizar(embeddings)
    except Exception as error:
        print(f"No se pudo actualizar el índice: {error}", file=sys.stderr)
        return 1
    print(
        f"Índice {embeddings.carpeta}: {resultado['fragmentos']} fragmentos de "
        f"{len(resultado['normas'])} normas; embeddings calculados: "
        f"{resultado['embeddings_calculados']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
