"""Lo que cada componente de la cadena promete entregar, escrito como código.

`exigir` se llama en las fronteras entre componentes. Si uno entrega algo distinto
de lo prometido, la cadena se detiene ahí y el error nombra al componente y al
campo, nunca el valor recibido, que podría ser un dato de la consulta o un secreto.
"""

from typing import Any

from pydantic import BaseModel, ConfigDict, TypeAdapter, ValidationError


class ContratoIncumplido(Exception):
    """Un componente entregó algo distinto de lo que prometió."""

    def __init__(self, mensaje: str, componente: str) -> None:
        super().__init__(mensaje)
        self.componente = componente


class _Contrato(BaseModel):
    # Un campo que el contrato no conoce es un error, no un dato que se ignora.
    model_config = ConfigDict(extra="forbid", strict=True)


class FragmentoRecuperado(_Contrato):
    """Lo que `recuperar` entrega por cada fragmento."""

    cita: int
    norma: str
    articulo: str | None
    enlace: str
    texto: str
    id: str
    distancia: float


class FuenteCitada(_Contrato):
    cita: int
    norma: str
    articulo: str | None
    enlace: str


class RespuestaEmpaquetada(_Contrato):
    """Lo que `empaquetar` entrega a quien llamó a la cadena."""

    respuesta: str
    fuentes: list[FuenteCitada]


def exigir(tipo: Any, valor: Any, componente: str) -> None:
    """Comprueba que `valor` cumple `tipo`, o falla nombrando al componente."""
    try:
        TypeAdapter(tipo).validate_python(valor, strict=True)
    except ValidationError as error:
        problemas = "; ".join(
            f"{'.'.join(str(p) for p in e['loc']) or 'valor'}: {e['msg']}" for e in error.errors()
        )
        mensaje = f"{componente} no cumple su contrato: {problemas}"
        raise ContratoIncumplido(mensaje, componente) from None
