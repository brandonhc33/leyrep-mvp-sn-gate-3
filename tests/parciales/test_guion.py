"""El medidor del guion: cada regla pasa con el guion del proyecto y falla cuando debe."""

import re

from verificacion import medir_guion as m

TEXTO = m.GUION.read_text(encoding="utf-8")
DICE = int(re.search(r"(\d+)\s+pruebas", TEXTO).group(1))


def test_el_guion_del_proyecto_cumple_las_reglas_que_no_ejecutan_pruebas():
    for regla in (
        m.secciones_y_tiempo, m.palabras_por_seccion, m.identificadores,
        m.riesgos_mayores, m.tecnologias, m.diapositivas, m.demo_coincide,
        m.pendientes_y_secretos,
    ):
        ok, evidencia = regla(TEXTO)
        assert ok, evidencia


def test_una_seccion_que_no_cabe_en_su_tiempo_falla():
    largo = TEXTO.replace("## 2. Arquitectura", "Otra frase de relleno. " * 12 + "\n\n## 2. Arquitectura")
    ok, evidencia = m.palabras_por_seccion(largo)
    assert not ok
    assert "problema" in evidencia


def test_lo_que_no_se_dice_en_voz_alta_no_cuenta():
    assert m.palabras(m.hablado("Una frase.\n- un paso\n| una | tabla |\n## Un título")) == 2


def test_un_tiempo_que_no_suma_ocho_falla():
    ok, evidencia = m.secciones_y_tiempo(
        TEXTO.replace("## 2. Arquitectura (2 min)", "## 2. Arquitectura (3 min)")
    )
    assert not ok
    assert "9" in evidencia


def test_una_seccion_que_falta_se_nombra():
    ok, evidencia = m.secciones_y_tiempo(TEXTO.replace("## 5. Cierre (1 min)", "## Cierre"))
    assert not ok
    assert "cierre" in evidencia


def test_un_identificador_que_no_existe_falla():
    ok, evidencia = m.identificadores(TEXTO.replace("(D-07)", "(D-99)"))
    assert not ok
    assert "D-99 no existe" in evidencia


def test_una_parte_de_riesgos_sin_limitaciones_falla():
    riesgos = m.cuerpo_de(TEXTO, "riesgos")
    sin_lim = TEXTO.replace(riesgos, re.sub(r"\(LIM-\d{2}\)", "", riesgos))
    ok, evidencia = m.identificadores(sin_lim)
    assert not ok
    assert "riesgos no cita ningún LIM-" in evidencia


def test_otros_codigos_no_se_leen_como_identificadores():
    assert m.citados("CA-11, RF-04, RNF-05, PASO-1 y la Ley 20.920") == set()
    assert m.citados("MP-15, H-05, G-01 y P-04") == {"MP-15", "H-05", "G-01", "P-04"}


def test_callar_el_riesgo_mayor_falla():
    ok, evidencia = m.riesgos_mayores(TEXTO.replace("R-06", "R-02"))
    assert not ok
    assert "no se nombra: R-06" in evidencia


def test_una_cifra_vieja_falla(monkeypatch):
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: DICE + 1)
    ok, evidencia = m.cifras(TEXTO)
    assert not ok
    assert f"dice {DICE} pruebas y hay {DICE + 1}" in evidencia


def test_las_cifras_vigentes_pasan(monkeypatch):
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: DICE)
    ok, evidencia = m.cifras(TEXTO)
    assert ok, evidencia


def test_una_cifra_que_cruza_de_linea_se_lee(monkeypatch):
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: DICE)
    ok, evidencia = m.cifras("La matriz tiene 12\nriesgos.")
    assert not ok
    assert "dice 12 riesgos" in evidencia


def test_un_guion_sin_cifras_no_pasa_en_vacio():
    ok, _ = m.cifras("Un guion sin números.")
    assert not ok


def test_una_tecnologia_que_no_se_usa_falla():
    ok, evidencia = m.tecnologias(TEXTO + "\nLas sesiones se guardan en Redis.\n")
    assert not ok
    assert "Redis" in evidencia


def test_demasiadas_diapositivas_falla():
    # Filas de más sobre las que ya tiene el guion, sean las que sean.
    filas = "".join(f"| {n} | Cierre | Otra |\n" for n in range(20, 20 + m.MAX_DIAPOSITIVAS))
    ok, evidencia = m.diapositivas(TEXTO.rstrip("\n") + "\n" + filas)
    assert not ok
    assert f"el máximo es {m.MAX_DIAPOSITIVAS}" in evidencia


def test_una_marca_de_pendiente_falla():
    ok, evidencia = m.pendientes_y_secretos(TEXTO + "\n[COMPLETAR] la frase final.\n")
    assert not ok
    assert "pendiente" in evidencia


def test_una_clave_en_el_guion_falla_sin_mostrarla():
    clave = "AIza" + "x" * 35
    ok, evidencia = m.pendientes_y_secretos(TEXTO + f"\nLa clave es {clave}\n")
    assert not ok
    assert "clave" in evidencia
    assert clave not in evidencia


def test_un_paso_que_no_coincide_falla():
    ok, evidencia = m.demo_coincide(TEXTO.replace("- PASO-5 Un ataque rechazado", "- PASO-5 Otro paso"))
    assert not ok
    assert "PASO-5 dice 'Otro paso'" in evidencia


def test_un_paso_de_menos_falla():
    ok, evidencia = m.demo_coincide(TEXTO.replace("- PASO-7 Una falla honesta sin modelo\n", ""))
    assert not ok
    assert "lista 6 pasos" in evidencia


def test_una_demo_sin_pasos_no_pasa_en_vacio():
    demo = m.cuerpo_de(TEXTO, "demo")
    ok, evidencia = m.demo_coincide(TEXTO.replace(demo, "\nSe muestra el servicio.\n\n"))
    assert not ok
    assert "no lista pasos" in evidencia
