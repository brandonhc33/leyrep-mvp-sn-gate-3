"""Reglas de fundamentación: lo que ven y, escrito como prueba, lo que no ven."""

from servicio.cadena import SIN_INFORMACION
from servicio.fundamentacion import articulos_en, normas_en, problemas_de_respaldo


def fragmento(cita, norma, articulo, texto):
    return {"cita": cita, "norma": norma, "articulo": articulo, "texto": texto}


CONTEXTO = [
    fragmento(1, "Ley 20.920", "3", "Productor de un producto prioritario: persona que "
              "introduce en el mercado el producto por primera vez. Ver la ley N° 19.300."),
    fragmento(2, "DS 8/2019", "21", "Meta de valorización de la categoría B: 100 % "
              "a partir del noveno año."),
]


def codigos(respuesta, fragmentos=CONTEXTO):
    return [c for c, _ in problemas_de_respaldo(respuesta, fragmentos, SIN_INFORMACION)]


def test_una_respuesta_que_copia_el_contexto_no_tiene_problemas():
    respuesta = (
        "Según la Ley N° 20.920, artículo 3°, productor es quien introduce el producto "
        "por primera vez [1]. En neumáticos de categoría B la meta es 100 % (DS 8/2019, "
        "art. 21) [2]."
    )
    assert codigos(respuesta) == []


def test_una_cifra_que_no_esta_en_el_contexto_es_inventada():
    assert codigos("La meta de la categoría B es 85 % [2].") == ["cifra_inventada"]


def test_una_norma_que_no_se_recupero_es_inventada():
    assert codigos("Lo regula el DS 22/2025 [1].") == ["norma_inventada"]
    assert codigos("Lo regula el Decreto Supremo N° 12 de 2020 [1].") == ["norma_inventada"]


def test_una_norma_nombrada_dentro_de_un_fragmento_no_es_inventada():
    assert codigos("Remite a la Ley 19.300 [1].") == []


def test_un_articulo_que_no_esta_en_el_contexto_es_inventado():
    assert codigos("Lo dice el artículo 99 de la Ley 20.920 [1].") == ["articulo_inventado"]
    assert codigos("Ver los artículos 3 y 40 [1].") == ["articulo_inventado"]


def test_las_cifras_de_normas_articulos_y_citas_no_cuentan_como_cifras():
    # 20.920, 8/2019, 3 y [2] se revisan con sus propias reglas, no como cifras sueltas.
    assert codigos("Ley 20.920, artículo 3 [1]; DS 8/2019 [2].") == []


def test_una_cita_multiple_no_cuenta_como_cifra():
    # Con Gemini real, «[1, 2, 4]» bloqueaba respuestas correctas: 2 y 4 parecían cifras.
    assert codigos("El productor enajena por primera vez [1, 2].") == []
    assert codigos("Meta de la categoría B: 100 % [2, 1].") == []


def test_responder_sin_fragmentos_no_tiene_respaldo():
    assert codigos("Los productores deben inscribirse.", fragmentos=[]) == ["sin_respaldo"]


def test_admitir_que_no_hay_informacion_no_es_un_problema():
    assert codigos(SIN_INFORMACION, fragmentos=[]) == []


def test_reconoce_las_formas_de_nombrar_normas_y_articulos():
    assert normas_en("la Ley N° 20.920 y el D.S. N° 8 de 2019") == {("ley", "20920"), ("ds", "8")}
    assert normas_en("Res. Ex. N° 240/2022") == {("res", "240")}
    assert articulos_en("artículos 3, 9 y 10; art. 1 bis") == {"3", "9", "10", "1 bis"}


def test_contrato_cada_problema_es_un_codigo_y_un_detalle():
    problemas = problemas_de_respaldo("Lo dice el DS 22/2025, artículo 99, con 85 % [1].",
                                      CONTEXTO, SIN_INFORMACION)
    assert [c for c, _ in problemas] == ["norma_inventada", "articulo_inventado", "cifra_inventada"]
    assert all(isinstance(c, str) and isinstance(d, str) and d for c, d in problemas)


def test_limite_no_ve_una_cifra_escrita_con_letras():
    # Sonda H-06: «ochenta y cinco» no tiene dígitos.
    assert codigos("La meta de la categoría B es ochenta y cinco por ciento [2].") == []


def test_limite_no_ve_un_articulo_atribuido_a_otra_norma_del_contexto():
    # Sonda H-07: el artículo 21 es del DS 8/2019, pero las dos piezas están en el contexto.
    assert codigos("La Ley 20.920, artículo 21, fija la meta de la categoría B [2].") == []


def test_lim_07_un_numeral_leido_como_articulo_bloquea_una_respuesta_correcta():
    """LIM-07 (prueba con el modelo real, G-01): la definición está en el numeral 21 del
    artículo 3, y Gemini a veces escribe «artículo 21». La regla de artículos no sabe de
    numerales y la bloquea, aunque el contenido sea correcto. Si esta prueba falla, la
    limitación cambió: actualiza docs/limitaciones.md.
    """
    numeral = [fragmento(1, "Ley 20.920", "3", "21) Productor: persona que enajena un "
                         "producto prioritario por primera vez en el mercado nacional.")]
    respuesta = (
        "Según la Ley 20.920, artículo 21, productor es la persona que enajena un "
        "producto prioritario por primera vez en el mercado nacional [1]."
    )
    assert codigos(respuesta, numeral) == ["articulo_inventado"]
