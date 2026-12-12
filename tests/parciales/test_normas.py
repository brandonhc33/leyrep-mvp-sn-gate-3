"""Normas e índice: no se pierde texto y solo entra lo que coincide con lo aprobado."""

import json
import shutil

import pytest

from servicio import config
from servicio.normas import indice
from servicio.normas.catalogo import NORMAS, RUTA_ACTIVAS, cargar_articulos, leer_activas
from servicio.normas.embeddings import EmbeddingsDePalabras
from servicio.normas.fragmentos import (
    CHUNK_SIZE,
    FRAGMENTO_MINIMO,
    fragmentar,
    verificar_cobertura,
)


def test_cada_norma_activa_esta_disponible_y_coincide_con_su_huella():
    fragmentos, normas = indice.preparar_activas()
    assert set(normas) == set(leer_activas())
    assert len(fragmentos) == sum(n["fragmentos"] for n in normas.values())


def test_el_corte_no_pierde_texto_ni_excede_el_tamano():
    for id_norma in NORMAS:
        articulos = cargar_articulos(id_norma)
        fragmentos = fragmentar(articulos)
        assert verificar_cobertura(articulos, fragmentos)["articulos"] == len(articulos)
        assert max(len(f.texto) for f in fragmentos) <= CHUNK_SIZE + FRAGMENTO_MINIMO


def test_un_articulo_cortado_no_deja_fragmentos_sueltos_demasiado_cortos():
    # Un resto como «e) Las demás que establezca esta ley.» queda cerca de cualquier pregunta.
    for id_norma in NORMAS:
        fragmentos = fragmentar(cargar_articulos(id_norma))
        por_articulo = {}
        for f in fragmentos:
            por_articulo.setdefault(f.id_articulo, []).append(f)
        cortos = [
            (f.id, len(f.texto))
            for grupo in por_articulo.values()
            if len(grupo) > 1
            for f in grupo
            if len(f.texto) < FRAGMENTO_MINIMO
        ]
        assert cortos == []


def test_el_ds_8_conserva_sus_34_articulos_y_cinco_transitorios():
    referencias = [a.referencia for a in cargar_articulos("ds-8-2019")]
    assert referencias[:34] == [f"Artículo {n}" for n in range(1, 35)]
    assert referencias[34:] == [
        f"Artículo {n} transitorio" for n in ("primero", "segundo", "tercero", "cuarto", "quinto")
    ]


def test_las_metas_de_neumaticos_estan_en_su_articulo():
    articulos = {a.referencia: a.texto for a in cargar_articulos("ds-8-2019")}
    assert "el 50% de los neumáticos introducidos" in articulos["Artículo 20"]
    assert "Un 2,4% del total debe ser recolectado en la Región de Antofagasta" in articulos["Artículo 20"]
    assert "el 100% de los neumáticos introducidos" in articulos["Artículo 21"]


def test_un_fragmento_nunca_mezcla_dos_articulos():
    articulos = cargar_articulos("ley-20920")
    textos = {a.id: a.texto for a in articulos}
    assert all(f.texto in textos[f.id_articulo] for f in fragmentar(articulos))


def test_un_texto_cambiado_despues_de_aprobarlo_no_entra_al_indice(tmp_path):
    for norma in NORMAS.values():
        destino = tmp_path / norma.archivo
        destino.parent.mkdir(parents=True)
        shutil.copy(config.RAIZ / norma.archivo, destino)
    ruta = tmp_path / NORMAS["ley-20920"].archivo
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    datos["fragmentos"][0]["texto"] += " Texto agregado sin revisión."
    ruta.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(ValueError, match="ley-20920"):
        indice.preparar_activas(RUTA_ACTIVAS, tmp_path)


def test_un_indice_que_no_existe_se_declara_no_disponible(tmp_path):
    with pytest.raises(indice.IndiceNoDisponible):
        indice.abrir(EmbeddingsDePalabras(), tmp_path)


def test_actualizar_dos_veces_no_recalcula_embeddings(tmp_path):
    embeddings = EmbeddingsDePalabras()
    primera = indice.actualizar(embeddings, tmp_path)
    segunda = indice.actualizar(embeddings, tmp_path)
    assert primera["embeddings_calculados"] == primera["fragmentos"]
    assert segunda["embeddings_calculados"] == 0


def test_contrato_del_indice(tmp_path):
    embeddings = EmbeddingsDePalabras()
    abierto = indice.asegurar(embeddings, tmp_path)
    (fragmento, distancia), = abierto.buscar(embeddings.embed_query("envase domiciliario"), 1)
    assert fragmento.documento == "DS 12/2020" and fragmento.referencia.startswith("Artículo")
    assert 0 <= distancia <= 2
    assert set(abierto.manifiesto["normas"]) == set(leer_activas())


class ColeccionConEmpate:
    """Devuelve dos fragmentos a la misma distancia, en un orden que no es el de sus ids."""

    def __init__(self):
        self.pedidos = None

    def query(self, query_embeddings, n_results, include):
        self.pedidos = n_results
        ids = ["z-c000", "a-c000", "m-c000"][:n_results]
        metadata = {c: 0 if c == "inicio" else "x" for c in indice.CAMPOS_METADATA}
        return {
            "ids": [ids],
            "documents": [["texto"] * len(ids)],
            "metadatas": [[metadata] * len(ids)],
            "distances": [[0.5, 0.5, 0.2][: len(ids)]],
        }


def test_un_empate_de_distancia_se_resuelve_siempre_igual():
    # Sin esto, el fragmento que entra en el último puesto cambia de un índice a otro.
    coleccion = ColeccionConEmpate()
    encontrados = indice.Indice(coleccion, {}).buscar([0.0], 2)
    assert [f.id for f, _ in encontrados] == ["m-c000", "a-c000"]
    assert coleccion.pedidos > 2
