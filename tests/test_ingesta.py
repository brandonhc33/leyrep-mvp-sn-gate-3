"""Repetir la conversión de cada PDF da los mismos archivos que usa el servicio."""

from pathlib import Path

import pytest

pytest.importorskip("pymupdf")
pytest.importorskip("pypdf")

from ingesta import ds_8_2019, ds_12_2020, ley_20920  # noqa: E402

CONVERSIONES = [
    (ley_20920, ["ley_20920.json", "ley_20920.txt"]),
    (ds_12_2020, ["ds_12_2020.json", "ds_12_2020.txt"]),
    (ds_8_2019, ["ds_8_2019.json", "ds_8_2019.txt"]),
]


@pytest.mark.parametrize(("modulo", "archivos"), CONVERSIONES, ids=["ley", "ds12", "ds8"])
def test_la_conversion_reproduce_los_archivos_guardados(modulo, archivos, tmp_path: Path):
    modulo.convertir(destino=tmp_path)
    for archivo in archivos:
        assert (tmp_path / archivo).read_bytes() == (modulo.CARPETA / archivo).read_bytes(), archivo


def test_un_pdf_que_no_es_la_norma_se_rechaza(tmp_path: Path):
    (tmp_path / ds_8_2019.ARCHIVO_PDF).write_bytes(
        (ds_12_2020.CARPETA / ds_12_2020.ARCHIVO_PDF).read_bytes()
    )
    with pytest.raises(ValueError, match="CVE 1881886"):
        ds_8_2019.convertir(carpeta=tmp_path, destino=tmp_path / "salida")


def test_contrato_de_un_fragmento_convertido(tmp_path: Path):
    fragmento = ds_8_2019.convertir(destino=tmp_path)["fragmentos"][0]
    assert set(fragmento) == {
        "id_fragmento", "documento", "referencia", "url", "fecha_consulta",
        "version_documento", "archivo_pdf", "sha256_pdf", "paginas", "texto",
    }
    assert fragmento["id_fragmento"] == "ds8-articulo-1" and fragmento["referencia"] == "Artículo 1"
