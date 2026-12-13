"""El generador de docs/api.md: sus piezas y que el comprobador falla cuando debe.

Va en tests/ y no en tests/parciales/ porque ejecuta la aplicación en memoria.
"""

import os

from verificacion import generar_api_md as g


def test_curl_de_un_get():
    assert g.curl({"metodo": "GET", "ruta": "/salud"}) == "curl -s http://127.0.0.1:8000/salud"


def test_curl_de_un_post_lleva_cabecera_y_cuerpo():
    orden = g.curl({"metodo": "POST", "ruta": "/consultas", "json": {"a": "é"}})
    assert "Content-Type: application/json" in orden
    assert "'{\"a\": \"é\"}'" in orden


def test_la_version_en_python_hace_la_misma_peticion():
    orden = g.python({"metodo": "POST", "ruta": "/consultas", "json": {"a": "é"}})
    assert "httpx2.post('http://127.0.0.1:8000/consultas', json={'a': 'é'})" in orden


def test_regla_resume_longitud_y_formato():
    assert g.regla({"minLength": 3, "maxLength": 500}) == "3 a 500 caracteres"
    assert "[a-z]" in g.regla({"pattern": "^[a-z]+$"})
    assert g.regla({}) == "sin restricción"


def test_cada_ruta_se_documenta_bajo_su_plantilla():
    rutas = ["/salud", "/estado/{producto}"]
    assert g.ruta_de("/estado/pilas", rutas) == "/estado/{producto}"
    assert g.ruta_de("/salud", rutas) == "/salud"


def test_un_ejemplo_con_variables_dice_como_se_obtiene():
    ej = {"entorno": {"MODELO": "real", "GEMINI_API_KEY": None}}
    assert g.condicion(ej) == [
        "Se obtiene arrancando el servicio con `MODELO=real` y sin `GEMINI_API_KEY`.",
        "",
    ]


def test_el_entorno_de_un_ejemplo_se_restaura(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("PERMITIR_RESPALDO", "0")
    with g.con_entorno({"PERMITIR_RESPALDO": "1"}):
        assert "MODELO" not in os.environ
        assert os.environ["PERMITIR_RESPALDO"] == "1"
    assert os.environ["MODELO"] == "real"
    assert os.environ["PERMITIR_RESPALDO"] == "0"


def test_todas_las_operaciones_tienen_ejemplos():
    assert g.sin_ejemplos(g.app.openapi()) == []


def test_una_operacion_sin_ejemplos_se_nombra(monkeypatch):
    monkeypatch.setattr(g, "EJEMPLOS", g.EJEMPLOS[:1])
    faltan = g.sin_ejemplos(g.app.openapi())
    assert "POST /consultas" in faltan


def test_comprobar_detecta_un_documento_viejo(tmp_path, monkeypatch):
    viejo = tmp_path / "api.md"
    viejo.write_text("# otra cosa", encoding="utf-8")
    monkeypatch.setattr(g, "SALIDA", viejo)
    assert g.main(["--comprobar"]) == 1


def test_comprobar_acepta_el_documento_nuevo_y_no_trae_trazas(tmp_path, monkeypatch):
    nuevo = tmp_path / "api.md"
    monkeypatch.setattr(g, "SALIDA", nuevo)
    assert g.main([]) == 0
    assert g.main(["--comprobar"]) == 0
    assert not g.TRAZA.search(nuevo.read_text(encoding="utf-8"))
