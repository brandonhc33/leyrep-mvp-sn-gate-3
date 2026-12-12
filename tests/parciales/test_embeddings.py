"""El embedding local: qué palabras considera iguales y que es repetible."""

import pytest

from servicio.normas.embeddings import EmbeddingsDePalabras, palabras


def raiz(palabra):
    (unica,) = palabras(palabra)
    return unica


@pytest.mark.parametrize(
    ("singular", "plural"),
    [
        ("sanción", "sanciones"),
        ("infracción", "infracciones"),
        ("productor", "productores"),
        ("envase", "envases"),
        ("meta", "metas"),
        ("neumático", "neumáticos"),
        ("obligación", "obligaciones"),
        ("cumplimiento", "cumplimientos"),
    ],
)
def test_el_singular_y_el_plural_son_la_misma_palabra(singular, plural):
    assert raiz(singular) == raiz(plural)


@pytest.mark.parametrize(
    "familia",
    [
        ("fiscaliza", "fiscalizar", "fiscalización"),
        ("cumple", "cumplir", "cumplimiento"),
        ("aplican", "aplicar", "aplicación"),
        ("valoriza", "valorizar", "valorización"),
    ],
)
def test_un_verbo_y_sus_derivados_son_la_misma_palabra(familia):
    assert len({raiz(p) for p in familia}) == 1


def test_no_junta_palabras_distintas():
    assert raiz("producto") != raiz("productor")
    assert raiz("ley") != raiz("leyenda")


def test_las_palabras_vacias_y_los_signos_no_cuentan():
    assert palabras("¿Qué es la ley?") == palabras("LEY")


def test_el_mismo_texto_da_el_mismo_vector():
    e = EmbeddingsDePalabras()
    assert e.embed_query("metas de envases") == e.embed_documents(["metas de envases"])[0]


def test_casi_todas_las_raices_de_las_normas_tienen_su_propia_posicion():
    # Dos palabras en la misma posición cuentan como iguales: «conducir» coincidía con «año».
    from servicio.normas import indice

    fragmentos, _ = indice.preparar_activas()
    raices = {p for f in fragmentos for p in palabras(f.texto)}
    e = EmbeddingsDePalabras()
    ocupadas = {e.posicion(r) for r in raices}
    assert 1 - len(ocupadas) / len(raices) < 0.05



def test_contrato_del_embedding():
    e = EmbeddingsDePalabras()
    documentos = e.embed_documents(["metas de envases", ""])
    pregunta = e.embed_query("metas de envases")
    for vector in (*documentos, pregunta):
        assert len(vector) == e.dimensiones
        assert all(isinstance(v, float) for v in vector)
        assert abs(sum(v * v for v in vector) - 1) < 1e-9
    assert isinstance(e.nombre, str) and isinstance(e.carpeta, str)
    assert e.gratis is True and 0 < e.umbral_distancia < 1
