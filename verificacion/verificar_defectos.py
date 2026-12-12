"""Introduce un defecto en una copia del proyecto y comprueba si una prueba lo ve.

    python -m verificacion.verificar_defectos ARCHIVO "TEXTO_ACTUAL" "TEXTO_NUEVO" PRUEBA

El proyecto no se toca: el cambio se hace en una copia temporal. Termina con
código 0 si alguna prueba del archivo indicado falla con el defecto, y con 1 si
todas siguen pasando.
"""

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

IGNORAR = shutil.ignore_patterns(
    "__pycache__", ".pytest_cache", ".ruff_cache", ".git", ".venv", "indice_normas", "*.pdf"
)


def main(archivo, viejo, nuevo, prueba):
    origen = Path(archivo)
    if not origen.exists() or not Path(prueba).exists():
        print("ERROR no existe el archivo o la prueba indicada")
        return 2
    veces = origen.read_text(encoding="utf-8").count(viejo)
    if veces != 1:
        print(f"ERROR el texto aparece {veces} veces en {archivo};")
        print("      usa un fragmento que aparezca exactamente una vez")
        return 2
    with tempfile.TemporaryDirectory() as tmp:
        copia = Path(tmp) / "copia"
        shutil.copytree(".", copia, ignore=IGNORAR)
        destino = copia / archivo
        destino.write_text(
            destino.read_text(encoding="utf-8").replace(viejo, nuevo), encoding="utf-8"
        )
        r = subprocess.run(
            [sys.executable, "-m", "pytest", prueba, "-q", "--tb=no", "-p", "no:cacheprovider"],
            cwd=copia,
            capture_output=True,
            text=True,
        )
    fallan = re.findall(r"^(?:FAILED|ERROR) (\S+)", r.stdout, re.MULTILINE)
    print(f"defecto en {archivo}: {viejo!r} -> {nuevo!r}")
    if fallan:
        print(f"DETECTADO: fallan {len(fallan)} prueba(s) de {prueba}")
        for nombre in fallan:
            print("  ", nombre.split("::")[-1])
        return 0
    print(f"NO DETECTADO: todas las pruebas de {prueba} siguen pasando")
    return 1


if __name__ == "__main__":
    if len(sys.argv) != 5:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(*sys.argv[1:]))
