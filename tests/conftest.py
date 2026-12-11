"""Las pruebas usan un índice propio, en una carpeta temporal, y el modelo simulado."""

import pytest

from servicio import logica


@pytest.fixture(scope="session", autouse=True)
def entorno_de_pruebas(tmp_path_factory):
    parche = pytest.MonkeyPatch()
    parche.setenv("DIRECTORIO_INDICE", str(tmp_path_factory.mktemp("indice_normas")))
    parche.setenv("MODELO", "simulado")
    parche.delenv("GEMINI_API_KEY", raising=False)
    logica.olvidar_buscadores()
    yield
    logica.olvidar_buscadores()
    parche.undo()
