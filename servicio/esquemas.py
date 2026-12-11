"""El contrato de la API: qué entra y qué sale."""

from pydantic import BaseModel, ConfigDict, Field


class Consulta(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    pregunta: str = Field(
        min_length=3,
        max_length=500,
        description="Pregunta sobre la Ley REP, en lenguaje natural.",
        examples=["¿Qué es un productor de un producto prioritario?"],
    )


class Fuente(BaseModel):
    cita: int = Field(description="Número con que la respuesta cita esta fuente, como [1].")
    norma: str = Field(description="Norma o acto oficial que respalda la respuesta.")
    articulo: str | None = Field(
        description="Artículo citado; nulo si la fuente es un acto del registro de estado."
    )
    enlace: str = Field(description="Enlace a la publicación oficial.")


class Respuesta(BaseModel):
    respuesta: str = Field(description="Texto de la respuesta, con sus citas entre corchetes.")
    fuentes: list[Fuente] = Field(
        description="Fuentes citadas; vacía si las normas no cubren la pregunta."
    )
    traza_id: str = Field(description="Identificador para ubicar la consulta en los registros.")


class EstadoProducto(BaseModel):
    producto: str = Field(description="Identificador del producto prioritario.")
    nombre: str = Field(description="Nombre del producto.")
    estado: str = Field(description="Resumen del estado normativo según el último acto leído.")
    fecha: str = Field(description="Fecha de publicación del acto, como AAAA-MM-DD.")
    fuente: str = Field(description="Acto oficial del que sale el resumen.")
    enlace: str = Field(description="Enlace a la publicación oficial del acto.")
    revisado: str = Field(description="Fecha en que una persona leyó el acto, como AAAA-MM-DD.")


class Salud(BaseModel):
    estado: str = Field(description="«ok» si el servicio puede atender; «error» si no.")
    entorno: str = Field(description="Entorno configurado, como «desarrollo».")
    modelo: str = Field(description="«configurado» si hay clave del modelo real; «sin clave» si no.")
    modelo_activo: str = Field(description="Modelo que atiende las consultas, o «ninguno».")
    motivo: str | None = Field(default=None, description="Por qué no puede atender, si aplica.")


class CampoInvalido(BaseModel):
    campo: str = Field(description="Campo que no cumple la regla.")
    problema: str = Field(description="Qué regla incumple.")


class ErrorRespuesta(BaseModel):
    codigo: str = Field(description="Código estable del error.")
    mensaje: str = Field(description="Explicación legible del error.")
    campos: list[CampoInvalido] | None = Field(
        default=None, description="Detalle por campo, si aplica."
    )
