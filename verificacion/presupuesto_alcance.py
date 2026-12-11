"""Comprueba que el alcance de la ficha cabe en las horas disponibles.

Uso, desde la raíz del repositorio:
    python -m verificacion.presupuesto_alcance

Las horas son estimaciones del autor al 4 de diciembre de 2026. Si
cambian, se cambian aquí y en la sección 5 de la ficha.
Adaptado del bloque 33 del programa.
"""

# Tareas con tecnología que nunca se usó cuestan más de lo que parece
FACTOR_NOVEDAD = 1.5
# Horas de trabajo entre el 4 y el 13 de diciembre de 2026 (estimación)
HORAS_DISPONIBLES = 50
# Parte reservada para pruebas, documentación y ensayo de la defensa
RESERVA_PRUEBAS_DOCS = 0.30
# Parte reservada para imprevistos
MARGEN_IMPREVISTOS = 0.20
CAPAS_OBLIGATORIAS = {"api", "rag", "contenedor"}

funcionalidades = [
    {"id": "RF-01", "horas": 4, "capa": "api",
     "nombre": "Endpoint de consulta con respuesta, fuentes y traza",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RF-02", "horas": 6, "capa": "rag",
     "nombre": "Citas con norma y articulo de tres normas (suma el DS 8)",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RF-03", "horas": 1, "capa": "rag",
     "nombre": "Abstencion ante preguntas fuera de las normas",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RF-04", "horas": 2, "capa": "api",
     "nombre": "Registro de estado normativo por producto",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RF-05", "horas": 3, "capa": "interfaz",
     "nombre": "Pagina web que consulta la API y muestra las fuentes",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RNF-03", "horas": 4, "capa": "contenedor",
     "nombre": "Imagenes y composicion que levantan con un comando",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RNF-01/02/04", "horas": 5, "capa": "seguridad",
     "nombre": "Filtro de entrada, registros sin contenido y tiempos",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RF-06", "horas": 4, "capa": "interfaz",
     "nombre": "Chat con historial de la sesion y fuentes desplegables",
     "tipo": "deseable", "novedad": False, "sistema_real": False},
    {"id": "RF-07", "horas": 4, "capa": "interfaz",
     "nombre": "Panel de estado de solo lectura",
     "tipo": "deseable", "novedad": False, "sistema_real": False},
    {"id": "RF-08", "horas": 8, "capa": "rag",
     "nombre": "DS 22/2025 y Res. Ex. 240/2022 en el corpus",
     "tipo": "deseable", "novedad": False, "sistema_real": False},
    {"id": "RF-09", "horas": 3, "capa": "otra",
     "nombre": "Aprobacion humana antes de activar una norma",
     "tipo": "deseable", "novedad": False, "sistema_real": False},
    {"id": "RF-10", "horas": 8, "capa": "otra",
     "nombre": "Integracion con WhatsApp o un CRM",
     "tipo": "deseable", "novedad": True, "sistema_real": True},
    {"id": "RF-11", "horas": 12, "capa": "otra",
     "nombre": "Administracion web de normas y prompts con usuarios",
     "tipo": "deseable", "novedad": True, "sistema_real": False},
]


def horas_reales(f):
    return f["horas"] * (FACTOR_NOVEDAD if f["novedad"] else 1)


def presupuesto():
    neto = 1 - RESERVA_PRUEBAS_DOCS - MARGEN_IMPREVISTOS
    return round(HORAS_DISPONIBLES * neto, 2)


def recortar(lista):
    limite = presupuesto()
    usado = 0.0
    dentro, fuera = [], []
    orden = sorted(
        lista,
        key=lambda f: (f["tipo"] != "imprescindible", horas_reales(f)),
    )
    for f in orden:
        h = horas_reales(f)
        if f["sistema_real"]:
            fuera.append((f, "requiere datos o sistemas reales"))
        elif usado + h <= limite:
            dentro.append(f)
            usado += h
        else:
            fuera.append((f, "no cabe en el presupuesto"))
    return dentro, fuera, usado


def informe(lista):
    pedido = sum(horas_reales(f) for f in lista)
    dentro, fuera, usado = recortar(lista)
    print(
        f"Pedido: {pedido:.1f} h | Presupuesto: {presupuesto():.1f} h "
        f"({pedido / presupuesto():.1f} veces lo disponible)"
    )
    print(f"\nDENTRO DEL MVP ({usado:.1f} h):")
    for f in dentro:
        print(
            f"  {f['id']} {f['nombre']} [{f['capa']}, {horas_reales(f):.1f} h]"
        )
    print("\nFUERA DE ALCANCE:")
    for f, motivo in fuera:
        print(f"  {f['id']} {f['nombre']} -> {motivo}")
    faltantes = CAPAS_OBLIGATORIAS - {f["capa"] for f in dentro}
    if faltantes:
        print(
            "\nATENCION: capas obligatorias sin cubrir:",
            ", ".join(sorted(faltantes)),
        )
    else:
        print("\nLas tres capas obligatorias estan cubiertas.")


if __name__ == "__main__":
    informe(funcionalidades)
