"""La comparación de modelos: las cifras salen del texto de cada respuesta, sin llamar a Gemini."""

import json

from verificacion import comparar_modelos as c

NOTA = "Nota: esta respuesta se basa en copias de las normas y no comprueba si siguen vigentes."


def _fila(estado, ms, respuesta="", intentos=1):
    return {"pregunta": "p", "estado": estado, "ms": ms, "intentos": intentos,
            "texto_del_modelo": respuesta, "respuesta": respuesta, "citas": []}


def _medicion(modelo="gemini-de-prueba", nivel=""):
    return {
        "modelo": modelo, "razonamiento": nivel, "fecha": "2026-12-18",
        "respuestas": [
            _fila("respondida", 4000, f"Es quien vende por primera vez.\n* Detalle [1].\n{NOTA}"),
            _fila("respondida", 8000, "Según el contexto proporcionado, la UTA y el NFU [1].", intentos=2),
            _fila("respondida", 6000, f"Debe valorзировать los residuos [2].\n{NOTA}"),
            _fila("abstención", 2000, "No encuentro esa información."),
            _fila("registro de estado", 0),
            _fila("error", 0, intentos=4),
        ],
    }


def test_las_cifras_salen_del_texto_y_el_registro_de_estado_no_cuenta():
    m = c.metricas(_medicion())
    assert m["al_modelo"] == 5
    assert (m["respondidas"], m["abstenciones"], m["bloqueadas"], m["errores"]) == (3, 1, 0, 1)
    # Los tiempos son los de las respuestas que llegaron: 2, 4, 6 y 8 segundos.
    assert (m["mediana_s"], m["maximo_s"]) == (5.0, 8.0)
    assert (m["contexto"], m["jerga"], m["con_nota"]) == (1, 2, 2)
    assert m["letras_ajenas"] == 1
    assert m["reintentadas"] == 2


def test_una_medicion_sin_el_dato_de_intentos_no_se_cuenta_como_cero():
    medicion = _medicion()
    del medicion["respuestas"][0]["intentos"]
    assert c.metricas(medicion)["reintentadas"] is None
    assert "| Necesitaron más de un intento | sin dato |" in c.tabla([medicion])


def test_el_ordinal_no_se_confunde_con_otro_alfabeto():
    assert not c.LETRA_AJENA.search("En la Ley 20.920, artículo 6º, el señor Núñez")
    assert c.LETRA_AJENA.search("valorзировать")


def test_la_primera_oracion_termina_en_el_punto_o_los_dos_puntos():
    assert c.primera_oracion("Es un fondo del Ministerio. Lo usan los municipios.") == "Es un fondo del Ministerio."
    assert c.primera_oracion("Las sanciones son: amonestación y multa.") == "Las sanciones son:"


def test_la_tabla_sigue_el_orden_y_nombra_el_razonamiento(tmp_path):
    for modelo, nivel in [("gemini-pro-latest", ""), ("gemini-3.5-flash", "low")]:
        c.ruta_de(modelo, nivel, tmp_path).write_text(json.dumps(_medicion(modelo, nivel)), encoding="utf-8")
    tabla = c.tabla(c.cargar(tmp_path))
    encabezado = tabla.splitlines()[0]
    assert encabezado.index("`gemini-3.5-flash`, razonamiento low") < encabezado.index("`gemini-pro-latest`")
    assert "| Respondidas | 3 de 5 | 3 de 5 |" in tabla
    assert "| Segundos por respuesta, mediana | 5,0 | 5,0 |" in tabla


def test_la_tabla_reemplaza_solo_lo_que_esta_entre_las_marcas():
    documento = f"Antes\n{c.INICIO_TABLA}\nvieja\n{c.FIN_TABLA}\nDespués\n"
    nuevo = c.con_tabla(documento, [_medicion()])
    assert nuevo.startswith(f"Antes\n{c.INICIO_TABLA}\n| |")
    assert nuevo.endswith(f"{c.FIN_TABLA}\nDespués\n")
    assert "vieja" not in nuevo
    assert c.con_tabla(nuevo, [_medicion()]) == nuevo


def test_una_pregunta_que_falla_cuatro_veces_queda_como_error():
    llamadas, esperas = [], []

    def falla(pregunta):
        llamadas.append(pregunta)
        raise TimeoutError("sin respuesta")

    fila = c.consultar_con_reintentos("¿Qué es?", consultar=falla, esperar=esperas.append)
    assert fila["estado"] == "error" and fila["pregunta"] == "¿Qué es?" and fila["intentos"] == c.INTENTOS
    assert len(llamadas) == c.INTENTOS
    # Espera entre intentos, no después del último.
    assert esperas == [c.ESPERA_S] * (c.INTENTOS - 1)


def test_un_reintento_que_funciona_entrega_la_respuesta():
    intentos = iter([TimeoutError("lento"), {"estado": "respondida"}])

    def consultar(pregunta):
        resultado = next(intentos)
        if isinstance(resultado, Exception):
            raise resultado
        return resultado

    fila = c.consultar_con_reintentos("p", consultar=consultar, esperar=lambda s: None)
    assert fila == {"estado": "respondida", "intentos": 2}


def test_las_preguntas_son_las_diez_de_prueba_y_cinco_frecuentes():
    assert len(c.PREGUNTAS) == 15 and len(set(c.PREGUNTAS)) == 15
