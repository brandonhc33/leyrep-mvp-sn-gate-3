"""Corte de los artículos en fragmentos y comprobación de que no se pierde texto."""

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Any

from langchain_text_splitters import RecursiveCharacterTextSplitter

from servicio.normas.catalogo import Articulo

CHUNK_SIZE = 800
CHUNK_OVERLAP = 100
# Un trozo más corto se une a su vecino del mismo artículo.
FRAGMENTO_MINIMO = 200
CAMPOS_METADATA = (
    "norma", "documento", "referencia", "version", "url", "sha256_pdf", "id_articulo", "inicio",
)


@dataclass(frozen=True)
class Fragmento:
    """Un trozo de un artículo. `inicio` es su posición dentro del texto del artículo."""

    id: str
    texto: str
    norma: str
    documento: str
    referencia: str
    version: str
    url: str
    sha256_pdf: str
    id_articulo: str
    inicio: int

    def metadata(self) -> dict[str, Any]:
        datos = asdict(self)
        return {campo: datos[campo] for campo in CAMPOS_METADATA}


def huella(datos: Any) -> str:
    """Huella estable de un contenido JSON, sin depender de su sangría."""
    texto = json.dumps(datos, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def serializar(fragmentos: list[Fragmento]) -> list[dict[str, Any]]:
    return [asdict(f) for f in fragmentos]


def unir_cortos(
    trozos: list[tuple[int, int]], minimo: int = FRAGMENTO_MINIMO
) -> list[tuple[int, int]]:
    """Une cada trozo más corto que el mínimo con su vecino del mismo artículo.

    Los trozos son tramos (inicio, fin) del texto del artículo. Un resto de una línea, sin
    el contexto de su artículo, queda cerca de cualquier pregunta que comparta una palabra.
    """
    unidos: list[tuple[int, int]] = []
    for inicio, fin in trozos:
        if unidos and min(fin - inicio, unidos[-1][1] - unidos[-1][0]) < minimo:
            unidos[-1] = (unidos[-1][0], fin)
        else:
            unidos.append((inicio, fin))
    return unidos


def fragmentar(
    articulos: list[Articulo], chunk_size: int = CHUNK_SIZE, chunk_overlap: int = CHUNK_OVERLAP
) -> list[Fragmento]:
    """Corta dentro de cada artículo: un fragmento nunca mezcla dos artículos."""
    if chunk_size <= 0 or not 0 <= chunk_overlap < chunk_size:
        raise ValueError("Se requiere chunk_size > 0 y 0 <= chunk_overlap < chunk_size.")
    cortador = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        add_start_index=True,
        strip_whitespace=True,
    )
    fragmentos = []
    for articulo in articulos:
        trozos = [
            (t.metadata["start_index"], t.metadata["start_index"] + len(t.page_content))
            for t in cortador.create_documents([articulo.texto])
        ]
        for numero, (inicio, fin) in enumerate(unir_cortos(trozos)):
            fragmentos.append(
                Fragmento(
                    id=f"{articulo.id}-c{numero:03d}",
                    texto=articulo.texto[inicio:fin],
                    norma=articulo.norma,
                    documento=articulo.documento,
                    referencia=articulo.referencia,
                    version=articulo.version,
                    url=articulo.url,
                    sha256_pdf=articulo.sha256_pdf,
                    id_articulo=articulo.id,
                    inicio=inicio,
                )
            )
    return fragmentos


def verificar_cobertura(articulos: list[Articulo], fragmentos: list[Fragmento]) -> dict[str, int]:
    """Comprueba por posición que cada carácter visible de cada artículo quedó en un fragmento."""
    originales = {a.id: a for a in articulos}
    if not articulos or len(originales) != len(articulos):
        raise ValueError("Las normas deben tener artículos con identificadores únicos.")
    cubierto = {a.id: bytearray(len(a.texto)) for a in articulos}
    for f in fragmentos:
        origen = originales.get(f.id_articulo)
        if origen is None or f.inicio < 0:
            raise ValueError("Un fragmento no conserva su artículo o su posición de origen.")
        fin = f.inicio + len(f.texto)
        if not f.texto.strip() or origen.texto[f.inicio:fin] != f.texto:
            raise ValueError("Fragmento vacío o distinto del texto de su artículo.")
        cubierto[origen.id][f.inicio:fin] = b"\x01" * len(f.texto)
    ids = [f.id for f in fragmentos]
    if not fragmentos or len(ids) != len(set(ids)):
        raise ValueError("Los fragmentos deben tener identificadores únicos.")
    perdidos = sum(
        not marca and not caracter.isspace()
        for a in articulos
        for marca, caracter in zip(cubierto[a.id], a.texto, strict=True)
    )
    if perdidos:
        raise ValueError(f"El corte perdió {perdidos} caracteres de las normas.")
    return {"articulos": len(articulos), "fragmentos": len(fragmentos)}
