"""Índice Chroma persistente de las normas activas.

Se actualiza fragmento por fragmento: solo se calculan los embeddings del texto nuevo o
cambiado. Un manifiesto junto al índice guarda la versión, el enlace y la huella de cada
norma, y el índice solo se abre si coincide con las normas activas.
"""

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Protocol

import chromadb
from chromadb.config import Settings

from servicio import config
from servicio.normas.catalogo import RUTA_ACTIVAS, buscar_norma, cargar_articulos, leer_activas
from servicio.normas.fragmentos import (
    CAMPOS_METADATA,
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    Fragmento,
    fragmentar,
    huella,
    serializar,
    verificar_cobertura,
)

COLECCION = "normas-rep"
MANIFIESTO = "manifiesto.json"
LOTE = 25
# Fragmentos de más que se piden para ordenar los empates, y con cuántos decimales se
# considera que dos distancias son la misma.
MARGEN_DE_EMPATE = 5
DECIMALES_DE_DISTANCIA = 6


class IndiceNoDisponible(Exception):
    """El índice no existe, quedó a medias o no coincide con las normas activas."""


class Embeddings(Protocol):
    nombre: str
    carpeta: str
    dimensiones: int

    def embed_documents(self, textos: list[str]) -> list[list[float]]: ...

    def embed_query(self, texto: str) -> list[float]: ...


def preparar_norma(id_norma: str, raiz: Path = config.RAIZ) -> tuple[list[Fragmento], dict[str, Any]]:
    """Fragmentos y resumen de una norma, sin red. La huella cubre texto y datos de cita."""
    articulos = cargar_articulos(id_norma, raiz)
    fragmentos = fragmentar(articulos)
    conteo = verificar_cobertura(articulos, fragmentos)
    return fragmentos, {
        "norma": id_norma,
        "nombre": buscar_norma(id_norma).nombre,
        "version": articulos[0].version,
        "url": articulos[0].url,
        "sha256_pdf": articulos[0].sha256_pdf,
        "huella": huella(serializar(fragmentos)),
        **conteo,
    }


def preparar_activas(
    ruta_activas: Path = RUTA_ACTIVAS, raiz: Path = config.RAIZ
) -> tuple[list[Fragmento], dict[str, dict[str, Any]]]:
    """Solo prepara lo aprobado. Si el texto cambió después, hay que revisarlo otra vez."""
    fragmentos: list[Fragmento] = []
    normas: dict[str, dict[str, Any]] = {}
    for id_norma, aprobada in leer_activas(ruta_activas).items():
        de_norma, resumen = preparar_norma(id_norma, raiz)
        if resumen["huella"] != aprobada["huella"]:
            raise ValueError(
                f"El texto de {id_norma} no es el aprobado: revísalo y actualiza su huella."
            )
        fragmentos.extend(de_norma)
        normas[id_norma] = resumen
    if not fragmentos:
        raise ValueError("No hay normas activas para indexar.")
    return fragmentos, normas


def configuracion(embeddings: Embeddings) -> dict[str, Any]:
    return {
        "formato": 1,
        "coleccion": COLECCION,
        "chunk_size": CHUNK_SIZE,
        "chunk_overlap": CHUNK_OVERLAP,
        "modelo_embeddings": embeddings.nombre,
        "dimensiones": embeddings.dimensiones,
        "distancia": "cosine",
    }


def huella_indice(config_indice: dict[str, Any], normas: dict[str, dict[str, Any]]) -> str:
    return huella(
        {"configuracion": config_indice, "normas": {n: d["huella"] for n, d in normas.items()}}
    )


def carpeta_de(embeddings: Embeddings, directorio: Path | None = None) -> Path:
    return (directorio or config.directorio_indice()) / embeddings.carpeta


def _cliente(carpeta: Path):
    return chromadb.PersistentClient(
        path=str(carpeta.resolve()), settings=Settings(anonymized_telemetry=False)
    )


def leer_manifiesto(carpeta: Path) -> dict[str, Any]:
    try:
        datos = json.loads((carpeta / MANIFIESTO).read_text(encoding="utf-8"))
        if datos["estado"] not in ("completo", "en_proceso"):
            raise ValueError
        return datos
    except (OSError, ValueError, KeyError, TypeError):
        raise IndiceNoDisponible(f"no hay un índice de normas en {carpeta.name}") from None


def _guardar_manifiesto(carpeta: Path, datos: dict[str, Any]) -> None:
    temporal = carpeta / (MANIFIESTO + ".tmp")
    temporal.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporal.replace(carpeta / MANIFIESTO)


def _guardados(coleccion) -> dict[str, tuple[str, dict[str, Any]]]:
    datos = coleccion.get(include=["documents", "metadatas"])
    return {
        id_: (texto, dict(metadata or {}))
        for id_, texto, metadata in zip(
            datos["ids"], datos["documents"] or [], datos["metadatas"] or [], strict=True
        )
    }


def comparar(
    esperados: list[Fragmento], guardados: dict[str, tuple[str, dict[str, Any]]]
) -> dict[str, list[str]]:
    """Qué cambia, fragmento por fragmento. El vector depende solo del texto."""
    plan: dict[str, list[str]] = {
        "agregar": [], "reemplazar": [], "solo_metadata": [], "sin_cambios": [], "retirar": [],
    }
    for fragmento in esperados:
        previo = guardados.get(fragmento.id)
        if previo is None:
            plan["agregar"].append(fragmento.id)
        elif previo[0] != fragmento.texto:
            plan["reemplazar"].append(fragmento.id)
        elif previo[1] != fragmento.metadata():
            plan["solo_metadata"].append(fragmento.id)
        else:
            plan["sin_cambios"].append(fragmento.id)
    plan["retirar"] = sorted(set(guardados) - {f.id for f in esperados})
    return plan


def _pendiente(plan: dict[str, list[str]]) -> bool:
    return any(ids for cambio, ids in plan.items() if cambio != "sin_cambios")


def actualizar(
    embeddings: Embeddings,
    directorio: Path | None = None,
    *,
    ruta_activas: Path = RUTA_ACTIVAS,
    raiz: Path = config.RAIZ,
) -> dict[str, Any]:
    """Deja el índice igual a las normas activas y solo convierte el texto que cambió.

    Mientras trabaja, el manifiesto dice «en_proceso» y el índice no se puede abrir.
    """
    esperados, normas = preparar_activas(ruta_activas, raiz)
    config_indice = configuracion(embeddings)
    carpeta = carpeta_de(embeddings, directorio)
    if (carpeta / MANIFIESTO).exists():
        if leer_manifiesto(carpeta)["configuracion"] != config_indice:
            raise ValueError("El índice usa otra configuración. Elige una carpeta nueva.")
    carpeta.mkdir(parents=True, exist_ok=True)
    coleccion = _cliente(carpeta).get_or_create_collection(
        COLECCION, embedding_function=None, metadata={"hnsw:space": "cosine"}
    )
    plan = comparar(esperados, _guardados(coleccion))
    manifiesto = {
        "estado": "en_proceso",
        "configuracion": config_indice,
        "normas": normas,
        "huella_indice": huella_indice(config_indice, normas),
        "fragmentos": len(esperados),
        "actualizado": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    _guardar_manifiesto(carpeta, manifiesto)

    por_id = {f.id: f for f in esperados}
    nuevos = [por_id[i] for i in (*plan["agregar"], *plan["reemplazar"])]
    for inicio in range(0, len(nuevos), LOTE):
        lote = nuevos[inicio : inicio + LOTE]
        vectores = embeddings.embed_documents([f.texto for f in lote])
        if len(vectores) != len(lote) or any(len(v) != embeddings.dimensiones for v in vectores):
            raise ValueError("La cantidad o las dimensiones de los embeddings no coinciden.")
        coleccion.upsert(
            ids=[f.id for f in lote],
            documents=[f.texto for f in lote],
            metadatas=[f.metadata() for f in lote],
            embeddings=vectores,
        )
    for id_ in plan["solo_metadata"]:
        coleccion.update(ids=[id_], metadatas=[por_id[id_].metadata()])
    if plan["retirar"]:
        coleccion.delete(ids=plan["retirar"])
    if _pendiente(comparar(esperados, _guardados(coleccion))):
        raise ValueError("El índice no quedó igual a las normas activas.")

    manifiesto["estado"] = "completo"
    _guardar_manifiesto(carpeta, manifiesto)
    return {
        **manifiesto,
        "embeddings_calculados": len(nuevos),
        "cambios": {cambio: len(ids) for cambio, ids in plan.items()},
    }


class Indice:
    """Un índice abierto y comprobado. Solo busca; no crea ni corrige nada."""

    def __init__(self, coleccion, manifiesto: dict[str, Any]) -> None:
        self._coleccion = coleccion
        self.manifiesto = manifiesto

    def buscar(self, vector: list[float], k: int) -> list[tuple[Fragmento, float]]:
        """Devuelve distancias coseno: menor distancia significa mayor cercanía."""
        if not 1 <= k <= 20:
            raise ValueError("k debe estar entre 1 y 20.")
        # Chroma no promete un orden entre fragmentos a la misma distancia. Se piden algunos
        # más y se ordena aquí, para que el último puesto no dependa de cómo se construyó.
        datos = self._coleccion.query(
            query_embeddings=[vector],
            n_results=k + MARGEN_DE_EMPATE,
            include=["documents", "metadatas", "distances"],
        )
        encontrados = [
            (Fragmento(id=id_, texto=texto, **{c: metadata[c] for c in CAMPOS_METADATA}), distancia)
            for id_, texto, metadata, distancia in zip(
                datos["ids"][0],
                datos["documents"][0],
                datos["metadatas"][0],
                datos["distances"][0],
                strict=True,
            )
        ]
        encontrados.sort(key=lambda par: (round(par[1], DECIMALES_DE_DISTANCIA), par[0].id))
        return encontrados[:k]


def abrir(
    embeddings: Embeddings,
    directorio: Path | None = None,
    *,
    ruta_activas: Path = RUTA_ACTIVAS,
    raiz: Path = config.RAIZ,
) -> Indice:
    """Abre un índice completo e igual a las normas activas, o dice por qué no se puede."""
    carpeta = carpeta_de(embeddings, directorio)
    datos = leer_manifiesto(carpeta)
    if datos["estado"] != "completo":
        raise IndiceNoDisponible("la actualización del índice quedó a medias")
    if datos["configuracion"] != configuracion(embeddings):
        raise IndiceNoDisponible("el índice usa otro modelo de embeddings u otra configuración")
    esperados, normas = preparar_activas(ruta_activas, raiz)
    if datos["huella_indice"] != huella_indice(datos["configuracion"], normas):
        raise IndiceNoDisponible("las normas activas cambiaron y el índice no")
    try:
        coleccion = _cliente(carpeta).get_collection(COLECCION, embedding_function=None)
        desigual = _pendiente(comparar(esperados, _guardados(coleccion)))
    except Exception as error:
        raise IndiceNoDisponible(f"no se puede leer el índice ({type(error).__name__})") from error
    if desigual:
        raise IndiceNoDisponible("el contenido del índice no coincide con las normas activas")
    return Indice(coleccion, datos)


def asegurar(embeddings: Embeddings, directorio: Path | None = None) -> Indice:
    """Abre el índice. Si falta y construirlo no cuesta, lo construye primero."""
    try:
        return abrir(embeddings, directorio)
    except IndiceNoDisponible:
        if not getattr(embeddings, "gratis", False):
            raise
    actualizar(embeddings, directorio)
    return abrir(embeddings, directorio)
