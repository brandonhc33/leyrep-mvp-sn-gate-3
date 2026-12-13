"""Recuperar: numeración, corte por distancia y datos de cita de cada fragmento."""

from servicio import cadena, logica, modelos
from tests.parciales.dobles import BuscadorFijo, fragmento


def test_numera_los_fragmentos_desde_uno():
    buscador = BuscadorFijo([(fragmento(1), 0.3), (fragmento(2), 0.5)])
    assert [f["cita"] for f in cadena.recuperar("pregunta", buscador)] == [1, 2]


def test_deja_fuera_los_fragmentos_mas_lejanos_que_el_umbral():
    buscador = BuscadorFijo([(fragmento(1), 0.3), (fragmento(2), 0.95)], umbral_distancia=0.8)
    assert [f["id"] for f in cadena.recuperar("pregunta", buscador)] == ["prueba-1"]


def test_sin_umbral_conserva_todos_los_fragmentos():
    buscador = BuscadorFijo([(fragmento(1), 0.3), (fragmento(2), 0.95)], umbral_distancia=None)
    assert len(cadena.recuperar("pregunta", buscador)) == 2


def test_un_transitorio_conserva_su_nombre():
    buscador = BuscadorFijo([(fragmento(1, referencia="Artículo primero transitorio"), 0.3)])
    assert cadena.recuperar("pregunta", buscador)[0]["articulo"] == "primero transitorio"


def test_el_indice_real_trae_el_articulo_3_para_la_definicion_de_productor():
    buscador = logica.obtener_buscador("simulado")
    fragmentos = cadena.recuperar("¿Qué es un productor de un producto prioritario?", buscador)
    assert ("Ley 20.920", "3") in {(f["norma"], f["articulo"]) for f in fragmentos}


def test_el_indice_real_no_trae_nada_para_una_pregunta_ajena():
    buscador = logica.obtener_buscador("simulado")
    assert cadena.recuperar("¿Cuál es el sueldo mínimo en Chile?", buscador) == []


def test_contrato_de_recuperar():
    buscador = BuscadorFijo([(fragmento(1), 0.3)])
    (recuperado,) = cadena.recuperar("pregunta", buscador)
    assert set(recuperado) == {"cita", "norma", "articulo", "enlace", "texto", "id", "distancia"}
    assert recuperado["norma"] == "Ley 20.920" and recuperado["articulo"] == "3"


def test_el_umbral_separa_las_preguntas_cubiertas_de_las_ajenas():
    from servicio.normas.embeddings import EmbeddingsDePalabras
    from verificacion.medir_umbral import medir

    umbral = EmbeddingsDePalabras.umbral_distancia
    medidas = medir()
    assert all(distancia <= umbral for _, distancia in medidas["cubiertas"])
    assert all(distancia > umbral for _, distancia in medidas["ajenas"])


def test_lim_06_la_definicion_llega_pero_el_simulado_no_la_muestra():
    """LIM-06 (transferencia T-05): el numeral 30 del artículo 3 define la valorización.

    La búsqueda lo trae, pero dentro de un fragmento que empieza en el numeral 27, y el
    modelo simulado muestra solo el comienzo de cada fragmento. Si esta prueba falla, la
    limitación cambió: actualiza docs/limitaciones.md.
    """
    pregunta = "¿Qué es la valorización de residuos?"
    fragmentos = cadena.recuperar(pregunta, logica.obtener_buscador("simulado"))
    assert any("30) Valorización:" in f["texto"] for f in fragmentos)
    respuesta = modelos.ModeloSimulado().generar(cadena.construir_prompt(pregunta, fragmentos))
    assert "Valorización: Conjunto" not in respuesta


def test_lim_03_sanciones_no_recupera_el_articulo_de_sanciones():
    """LIM-03 (transferencia T-07): la pregunta usa la palabra del artículo 40, pero el
    artículo queda más lejos que el umbral. Si esta prueba falla, la limitación cambió:
    actualiza docs/limitaciones.md.
    """
    fragmentos = cadena.recuperar("¿Qué sanciones tiene la Ley REP?",
                                  logica.obtener_buscador("simulado"))
    assert ("Ley 20.920", "40") not in {(f["norma"], f["articulo"]) for f in fragmentos}
