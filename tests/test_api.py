"""Ejecuta la tabla de casos desde dentro, sin servidor: una prueba por caso."""

import pytest
from fastapi.testclient import TestClient

from servicio.main import app
from verificacion.casos import CASOS, ejecutar_caso

cliente = TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize("caso", CASOS, ids=[c["id"] for c in CASOS])
def test_caso(caso):
    ok, estado, cuerpo = ejecutar_caso(cliente, caso)
    assert ok, (
        f"{caso['id']}: esperado {caso['estado']} con {caso['contiene']!r}, "
        f"obtenido {estado}: {cuerpo[:80]}"
    )
