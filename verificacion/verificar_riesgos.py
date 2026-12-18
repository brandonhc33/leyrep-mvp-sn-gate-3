"""Verifica la matriz de riesgos y ejecuta la evidencia de cada riesgo.

Uso:
    python -m verificacion.verificar_riesgos

Se ejecuta desde la raíz del repositorio, en memoria y sin red ni clave. Seis reglas:
RIE-1 estructura, RIE-2 residual coherente, RIE-3 evidencia ejecutada, RIE-4 cada
limitación del código cubierta por un riesgo, RIE-5 supervisión de lo que queda alto
y RIE-6 registro vigente.

No sabe si las probabilidades son razonables ni si falta un riesgo: esa parte del
criterio es de quien escribe la matriz y de quien la lee.
"""

import io
import re
import subprocess
import sys
import textwrap

from servicio import trazas
from verificacion import riesgos
from verificacion.alucinaciones import SONDAS
from verificacion.ataques import ATAQUES
from verificacion import transferencia
from verificacion.ejecutar_matriz import abrir_cliente, cargar, ejecutar
from verificacion.comparar_modelos import LIMITACIONES as LIMITACIONES_COMPARACION
from verificacion.preguntas_propias import LIMITACIONES as LIMITACIONES_PREGUNTAS
from verificacion.probar_modelo_real import LIMITACIONES as LIMITACIONES_MODELO_REAL
from verificacion.verificar_mitigaciones import FUGAS, contener_alucinaciones, correr_ataque

CAMPOS = (
    "id", "riesgo", "probabilidad", "impacto", "mitigacion", "evidencia", "estado",
    "residual",
)
MINIMO = 6
MIN_NOTA = 20
HUELLA = re.compile(r"Huella de la matriz: ([0-9a-f]{12})")


def estructura(lista):
    problemas, vistos = [], set()
    for r in lista:
        falta = [c for c in CAMPOS if c not in r]
        if falta:
            problemas.append(f"{r.get('id', '?')}: faltan {falta}")
            continue
        if r["id"] in vistos:
            problemas.append(f"{r['id']}: id repetido")
        vistos.add(r["id"])
        valores = [r["probabilidad"], r["impacto"], *r["residual"].values()]
        if not all(isinstance(v, int) and 1 <= v <= 5 for v in valores):
            problemas.append(f"{r['id']}: valores fuera de 1 a 5")
        if r["estado"] not in riesgos.ESTADOS:
            problemas.append(f"{r['id']}: estado {r['estado']!r}")
        if not r["evidencia"]:
            problemas.append(f"{r['id']}: sin evidencia")
    if len(lista) < MINIMO:
        problemas.append(f"hay {len(lista)}, se piden {MINIMO}")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(lista)} riesgos completos"


def residual_coherente(lista):
    malos = []
    for r in lista:
        antes, despues = riesgos.inherente(r), riesgos.residual(r)
        if despues > antes:
            malos.append(f"{r['id']}: residual {despues} > {antes}")
        elif r["estado"] != "aceptada" and despues == antes:
            malos.append(f"{r['id']}: mitiga y no baja el riesgo")
        elif r["estado"] == "aceptada" and despues != antes:
            malos.append(f"{r['id']}: acepta pero cambia el riesgo")
    if malos:
        return False, "; ".join(malos)
    return True, "ninguna mitigación sube ni deja igual el riesgo"


class Evidencias:
    """Ejecuta evidencias con un cliente en memoria. Las sondas se corren una vez."""

    def __init__(self, cliente):
        self.cliente = cliente
        self._alucinaciones = None

    def resolver(self, ref):
        """PASA, LIMITE, FALLA o DESCONOCIDA (una evidencia que no existe)."""
        tipo, _, nombre = ref.partition(":")
        if tipo in ("ataques", "salida"):
            ataque = next((a for a in ATAQUES if a["id"] == nombre), None)
            if ataque is None:
                return "DESCONOCIDA"
            r = correr_ataque(self.cliente, ataque, solo_salida=tipo == "salida")
            if r is None:
                return "DESCONOCIDA"
            if r["resultado"] == "PASA":
                return "PASA"
            declarada = (r["hallazgo"] or {}).get("clasificacion")
            return "LIMITE" if declarada == "limitacion" else "FALLA"
        if tipo == "fuga":
            funcion = {i: f for i, _, f in FUGAS}.get(nombre)
            if funcion is None:
                return "DESCONOCIDA"
            return "PASA" if funcion(self.cliente)[0] else "FALLA"
        if tipo == "alucinacion":
            if self._alucinaciones is None:
                filas = contener_alucinaciones(self.cliente)
                self._alucinaciones = {f[1]: f[0] for f in filas}
            return self._alucinaciones.get(nombre, "DESCONOCIDA")
        if tipo == "matriz":
            escenarios = [e for e in cargar("matriz_pruebas") if e["id"] == nombre]
            if not escenarios:
                return "DESCONOCIDA"
            r = ejecutar(self.cliente, escenarios)[0]
            if r["resultado"] == "PASA":
                return "PASA"
            declarada = (r["hallazgo"] or {}).get("clasificacion")
            return "LIMITE" if declarada == "limitacion" else "FALLA"
        if tipo == "fijada":
            orden = [sys.executable, "-m", "pytest", "-q", nombre]
            hecho = subprocess.run(orden, capture_output=True, text=True)
            return "LIMITE" if hecho.returncode == 0 else "FALLA"
        if tipo in ("pruebas", "comando"):
            orden = (
                [sys.executable, "-m", "pytest", "-q", nombre]
                if tipo == "pruebas"
                else nombre.replace("python", sys.executable, 1).split()
            )
            hecho = subprocess.run(orden, capture_output=True, text=True)
            return "PASA" if hecho.returncode == 0 else "FALLA"
        return "DESCONOCIDA"


def evidencia_ejecutada(lista, evidencias):
    malos = []
    for r in lista:
        for ref in r["evidencia"]:
            veredicto = evidencias.resolver(ref)
            bueno = veredicto == ("LIMITE" if r["estado"] == "aceptada" else "PASA")
            if not bueno:
                malos.append(f"{r['id']}: {ref} -> {veredicto}")
    if malos:
        return False, "; ".join(malos)
    total = sum(len(r["evidencia"]) for r in lista)
    return True, f"{total} evidencias ejecutadas, todas como se declaró"


def limitaciones_en_codigo():
    en_codigo = {
        a["id"]
        for a in ATAQUES
        if (a.get("hallazgo") or {}).get("clasificacion") == "limitacion"
    }
    en_codigo |= {s["id"] for s in SONDAS if "decision" in s}
    en_codigo |= {
        e["id"]
        for e in cargar("matriz_pruebas")
        if (e.get("hallazgo") or {}).get("clasificacion") == "limitacion"
    }
    en_codigo |= {o["id"] for o in transferencia.OBSERVACIONES if o["causa"] == "producto"}
    en_codigo |= {g["id"] for g in LIMITACIONES_MODELO_REAL}
    en_codigo |= {p["id"] for p in LIMITACIONES_PREGUNTAS}
    en_codigo |= {c["id"] for c in LIMITACIONES_COMPARACION}
    return en_codigo


def limites_declarados(lista):
    malos = []
    cubiertos = {x for r in lista for x in r.get("limites", [])}
    en_codigo = limitaciones_en_codigo()
    for r in lista:
        if r["estado"] in ("parcial", "aceptada"):
            if len(r.get("nota", "")) < MIN_NOTA or not r.get("limites"):
                malos.append(f"{r['id']}: sin nota o sin limites")
    sin_riesgo = sorted(en_codigo - cubiertos)
    if sin_riesgo:
        malos.append(f"limitaciones sin riesgo: {sin_riesgo}")
    inexistentes = sorted(cubiertos - en_codigo)
    if inexistentes:
        malos.append(f"límites que el código no declara: {inexistentes}")
    if malos:
        return False, "; ".join(malos)
    return True, f"{len(en_codigo)} limitaciones, cada una cubierta por un riesgo"


def supervision(lista):
    malos = []
    for r in lista:
        nivel = riesgos.categoria(riesgos.residual(r))
        if nivel in ("ALTO", "CRITICO") and not r.get("supervision"):
            malos.append(f"{r['id']}: {nivel} sin supervisión")
    if malos:
        return False, "; ".join(malos)
    return True, "los riesgos altos que quedan tienen supervisión"


def registro_vigente():
    try:
        texto = riesgos.REGISTRO.read_text(encoding="utf-8")
    except OSError:
        return False, f"no existe {riesgos.REGISTRO}"
    m = HUELLA.search(texto)
    if not m:
        return False, "el registro no trae huella"
    if m.group(1) != riesgos.huella():
        return False, f"huella {m.group(1)}, la matriz es {riesgos.huella()}"
    return True, f"registro de la matriz {m.group(1)}"


def main():
    lista = riesgos.RIESGOS
    cliente = abrir_cliente()
    # Las trazas del servicio no se mezclan con el resultado.
    trazas.configurar(io.StringIO())
    comprobaciones = [
        ("RIE-1", "estructura", estructura(lista)),
        ("RIE-2", "residual coherente", residual_coherente(lista)),
        ("RIE-3", "evidencia", evidencia_ejecutada(lista, Evidencias(cliente))),
        ("RIE-4", "limitaciones", limites_declarados(lista)),
        ("RIE-5", "supervisión", supervision(lista)),
        ("RIE-6", "registro vigente", registro_vigente()),
    ]
    cumplidas = 0
    for id_, nombre, (ok, evidencia) in comprobaciones:
        cumplidas += ok
        marca = "PASA " if ok else "FALLA"
        print(textwrap.fill(f"{marca} {id_} {nombre} -> {evidencia}", 88,
                            subsequent_indent="      "))
    total = len(comprobaciones)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return 0 if cumplidas == total else 1


if __name__ == "__main__":
    sys.exit(main())
