"""El verificador del Gate 3, con resultados inventados: no ejecuta ninguna fuente."""

from verificacion import rubrica_gate3 as r
from verificacion import verificar_gate3 as g


def perfectos():
    return {f: (5, 5) for f in g.FUENTES}


def test_la_rubrica_suma_cien_y_cada_fuente_existe():
    assert sum(c["peso"] for c in r.CRITERIOS) == 100
    nombradas = {f for c in r.CRITERIOS + r.NO_COMPENSABLES for f in c["fuentes"]}
    assert nombradas <= set(g.FUENTES)


def test_todo_perfecto_da_cien_y_aprueba():
    filas = g.puntuar(perfectos())
    puntaje = sum(p for _, p, _ in filas)
    assert puntaje == 100
    assert g.decidir(puntaje, g.no_compensables_que_fallan(perfectos()), [])[0] == "APRUEBA"


def test_una_fuente_a_medias_resta_solo_su_parte():
    resultados = perfectos()
    resultados["readme"] = (4, 8)
    por_id = {c["id"]: p for c, p, _ in g.puntuar(resultados)}
    assert por_id["C7"] == 5 * (0.5 + 1) / 2
    assert por_id["C1"] == 10


def test_un_criterio_sin_evidencia_vale_cero():
    resultados = {f: v for f, v in perfectos().items() if f not in ("readme", "transferencia")}
    por_id = {c["id"]: p for c, p, _ in g.puntuar(resultados)}
    assert por_id["C7"] == 0


def test_un_secreto_expuesto_no_se_compensa_con_el_resto():
    resultados = perfectos()
    resultados["secretos"] = (4, 5)
    fallan = g.no_compensables_que_fallan(resultados)
    assert [nc["id"] for nc, _ in fallan] == ["NC-4"]
    assert g.decidir(95.0, fallan, [])[0] == "NO APRUEBA"


def test_sin_evidencia_de_un_no_compensable_tambien_falla():
    resultados = perfectos()
    del resultados["secretos"]
    fallan = g.no_compensables_que_fallan(resultados)
    assert "sin evidencia" in fallan[0][1]
    # Lo que solo confirma el evaluador no lo decide ningún programa.
    assert "NC-3" not in [nc["id"] for nc, _ in fallan]
    assert [i for i, _ in g.confirma_el_evaluador()] == ["NC-3", "NC-4"]


def test_sin_docker_el_resultado_es_provisional():
    assert g.decidir(100.0, [], ["stack"])[0] == "PROVISIONAL"


def test_bajo_el_umbral_no_aprueba():
    assert g.decidir(59.9, [], [])[0] == "NO APRUEBA"


def test_la_nota_sigue_la_escala_con_60_por_ciento_de_exigencia():
    assert g.nota(0) == 1.0
    assert g.nota(60) == 4.0
    assert g.nota(100) == 7.0


def test_bajo_el_umbral_la_nota_no_se_redondea_a_4():
    # Encontrado al provocar un fallo: 59,3 puntos se imprimían como nota 4,0.
    assert g.nota(59.3) == 3.9
    assert f"{g.nota(59.99):.1f}" == "3.9"


def test_se_leen_las_cifras_de_cada_forma_de_salida():
    assert g.leer_cifras("\n8 de 8 comprobaciones cumplidas\n", 0) == (8, 8)
    assert g.leer_cifras("\n5 de 5 pasos cumplidos\n", 0) == (5, 5)
    assert g.leer_cifras("2 failed, 176 passed, 3 skipped", 1, es_pytest=True) == (176, 178)
    assert g.leer_cifras("sin cuenta", 1) == (0, 1)


def test_un_fallo_despues_de_la_cuenta_resta():
    assert g.leer_cifras("\n8 de 8 comprobaciones cumplidas\nerror al escribir", 1) == (8, 9)


def test_la_causa_junta_las_lineas_sangradas():
    salida = "PASA  X-1 bien\nFALLA X-2 algo -> no cabe\n      en una línea\nPASA  X-3"
    assert g.primera_causa(salida, 1) == "X-2 algo -> no cabe en una línea"


def test_los_entregables_incluyen_la_presentacion_y_el_video():
    archivos = [a for _, lista in r.ENTREGABLES for a in lista]
    assert "docs/presentacion.pdf" in archivos
    assert "docs/video_demo.mp4" in archivos


def test_el_informe_dice_lo_que_no_demuestra():
    resultados = perfectos()
    filas = g.puntuar(resultados)
    texto = g.informe("sin Docker", resultados, filas, 100.0, [], ("PROVISIONAL", "falta"))
    assert "## Lo que este informe no demuestra" in texto
    assert "| NC-3 |" in texto
    assert "Commit evaluado:" in texto
