"""Las reglas del verificador del README, sobre textos escritos a mano."""

from verificacion import verificar_entrega as e
from verificacion import verificar_readme as v

BASE = """# Proyecto

## Requisitos
x
## Instalación para desarrollo
x
## Configuración
x
## Cómo arrancar
x
## Cómo comprobar que funciona
x
## Pruebas
x
## Decisiones técnicas
x
## Limitaciones conocidas
x
## Estructura del repositorio
x
## Problemas frecuentes
x
"""


def test_secciones_completas_pasan():
    ok, _ = v.secciones_presentes(BASE)
    assert ok


def test_los_titulos_numerados_cuentan_como_su_seccion():
    numerado = BASE.replace("## Requisitos", "## 6. Requisitos").replace(
        "## Cómo arrancar", "## 9. Cómo arrancar")
    ok, _ = v.secciones_presentes(numerado)
    assert ok
    assert e.titulos_de(numerado)[:4] == [
        "Requisitos", "Instalación para desarrollo", "Configuración", "Cómo arrancar"]


def test_un_numero_que_es_parte_del_titulo_no_se_quita():
    assert e.titulos_de("## 2026 en cifras\n") == ["2026 en cifras"]


def test_secciones_dice_cuales_faltan():
    ok, evidencia = v.secciones_presentes(BASE.replace("## Decisiones técnicas\nx\n", ""))
    assert not ok
    assert "Decisiones" in evidencia


def test_normal_ignora_tildes_y_mayusculas():
    assert v.normal("Cómo ARRANCAR") == "como arrancar"


def test_ruta_inexistente_se_nombra():
    ok, evidencia = v.rutas_validas("Mira `docs/no_existe.md`.")
    assert not ok
    assert "docs/no_existe.md" in evidencia


def test_sin_rutas_no_pasa_en_vacio():
    ok, _ = v.rutas_validas("Sin nada que citar.")
    assert not ok


def test_comando_a_archivo_inexistente_falla():
    ok, evidencia = v.comandos_validos("```\npython no_existe.py\n```")
    assert not ok
    assert "no_existe.py" in evidencia


def test_sin_comandos_no_pasa_en_vacio():
    ok, evidencia = v.comandos_validos("Solo texto, sin nada que ejecutar.")
    assert not ok
    assert "ningun comando" in evidencia


def test_un_modulo_propio_que_no_existe_se_nombra():
    ok, evidencia = v.comandos_validos("Ejecuta `python -m verificacion.no_existe`.")
    assert not ok
    assert "verificacion.no_existe" in evidencia


def test_las_variables_delante_del_comando_no_lo_ocultan():
    ok, evidencia = v.comandos_validos("`PUERTO_API=8010 python -m verificacion.no_existe`")
    assert not ok
    assert "verificacion.no_existe" in evidencia


def test_secreto_en_el_readme_se_detecta():
    ok, _ = v.sin_secretos("GEMINI_API_KEY=abcdefgh1234")
    assert not ok


def test_una_variable_que_el_codigo_lee_y_nadie_declara_se_nombra(tmp_path):
    (tmp_path / ".env.example").write_text("MODELO=simulado\n", encoding="utf-8")
    (tmp_path / "servicio").mkdir()
    (tmp_path / "servicio" / "config.py").write_text(
        'a = _variable("MODELO", "simulado")\nb = _variable("REGION", "cl")\n', encoding="utf-8"
    )
    readme = "## Configuración\n\n| `MODELO` | Configuración | El modelo. |\n"
    ok, evidencia = v.variables(readme, raiz=tmp_path)
    assert not ok
    assert evidencia == "REGION se lee en el codigo y no esta en .env.example"


def test_una_variable_sin_tipo_no_pasa(tmp_path):
    (tmp_path / ".env.example").write_text("MODELO=simulado\n", encoding="utf-8")
    (tmp_path / "servicio").mkdir()
    readme = "## Configuración\n\n- `MODELO`: el modelo que atiende.\n"
    ok, evidencia = v.variables(readme, raiz=tmp_path)
    assert not ok
    assert "MODELO no dice si es secreto o configuracion" in evidencia


def test_los_puertos_se_leen_aunque_compose_use_una_variable(tmp_path):
    (tmp_path / "compose.yaml").write_text(
        'ports:\n  - "127.0.0.1:${PUERTO_API:-8000}:8000"\n', encoding="utf-8"
    )
    assert v.puertos("En http://127.0.0.1:8000/docs", raiz=tmp_path)[0]
    ok, evidencia = v.puertos("En http://127.0.0.1:9090/docs", raiz=tmp_path)
    assert not ok
    assert evidencia == "el puerto 8000 de compose.yaml no esta; el README usa 9090 y compose.yaml no"
