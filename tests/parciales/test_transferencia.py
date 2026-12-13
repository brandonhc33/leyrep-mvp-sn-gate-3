"""La prueba de transferencia: la meta, las preguntas, el producto declarado y la huella."""

from verificacion import registrar_transferencia as reg
from verificacion import transferencia as t
from verificacion import verificar_transferencia as v


def test_la_meta_exige_tiempo_y_cero_preguntas():
    buena = {"llego_a_respuesta": True, "segundos": 30 * 60, "preguntas_al_autor": 0}
    assert reg.cumple(buena)
    assert not reg.cumple({**buena, "segundos": 30 * 60 + 1})
    assert not reg.cumple({**buena, "preguntas_al_autor": 1})
    assert not reg.cumple({**buena, "llego_a_respuesta": False})


def test_las_preguntas_de_cada_pasada_coinciden():
    ok, evidencia = v.preguntas_coherentes()
    assert ok, evidencia


def test_una_pregunta_de_mas_se_detecta(monkeypatch):
    pasadas = [dict(t.PASADAS[0], preguntas_al_autor=5), t.PASADAS[1]]
    monkeypatch.setattr(t, "PASADAS", pasadas)
    ok, evidencia = v.preguntas_coherentes()
    assert not ok
    assert "pasada 1" in evidencia


def test_un_producto_sin_limitacion_no_pasa(monkeypatch):
    producto = next(o for o in t.OBSERVACIONES if o["causa"] == "producto")
    monkeypatch.setattr(t, "OBSERVACIONES", [dict(producto, ref="pendiente")])
    ok, evidencia = v.productos_declarados()
    assert not ok
    assert producto["id"] in evidencia


def test_un_arreglo_que_no_esta_en_el_documento_se_nombra(monkeypatch):
    arreglada = next(o for o in t.OBSERVACIONES if o["causa"] == "documentacion")
    falsa = dict(arreglada, verificacion=("README.md", "una frase que no está"))
    monkeypatch.setattr(t, "OBSERVACIONES", [falsa])
    ok, evidencia = v.arreglos_aplicados()
    assert not ok
    assert arreglada["id"] in evidencia


def test_la_huella_cambia_si_cambia_una_observacion(monkeypatch):
    antes = reg.huella()
    monkeypatch.setattr(t, "OBSERVACIONES", [dict(t.OBSERVACIONES[0], que_paso="otra cosa")])
    assert reg.huella() != antes
