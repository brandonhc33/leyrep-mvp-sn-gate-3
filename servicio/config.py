"""Configuración por variables de entorno. Nada se lee al importar el módulo."""

import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
MODELOS_VALIDOS = ("simulado", "real")


class ConfiguracionIncompleta(Exception):
    """Falta una variable de entorno obligatoria."""


def _variable(nombre: str, por_omision: str) -> str:
    """Una variable vacía vale lo mismo que una ausente: Compose las entrega vacías."""
    return os.environ.get(nombre, "").strip() or por_omision


def entorno() -> str:
    """Dato de configuración: no es secreto y tiene valor por omisión."""
    return _variable("ENTORNO", "desarrollo")


def modelo_pedido() -> str:
    """Qué modelo se quiere usar: "simulado" (por omisión) o "real"."""
    return _variable("MODELO", "simulado").lower()


def respaldo_permitido() -> bool:
    """El respaldo del modelo real solo entra si alguien lo permite a propósito, con "1"."""
    return _variable("PERMITIR_RESPALDO", "0") == "1"


def modelo_real_en_pruebas() -> bool:
    """Las pruebas solo llaman a Gemini si alguien lo pide con "1": usa red y cuota."""
    return modelo_configurado() and _variable("PROBAR_MODELO_REAL", "0") == "1"


def nombre_modelo_real() -> str:
    return _variable("MODELO_GEMINI", "gemini-3.5-flash-lite")


def modelo_configurado() -> bool:
    """Dice si hay clave, nunca cuál es."""
    return bool(os.environ.get("GEMINI_API_KEY", "").strip())


def clave_modelo() -> str:
    """Entrega la clave solo cuando se necesita, nunca al importar."""
    clave = os.environ.get("GEMINI_API_KEY", "").strip()
    if not clave:
        raise ConfiguracionIncompleta("Falta la variable de entorno GEMINI_API_KEY.")
    return clave


def directorio_indice() -> Path:
    """Carpeta de los índices; cada modelo de embeddings usa una subcarpeta propia."""
    return Path(_variable("DIRECTORIO_INDICE", str(RAIZ / "indice_normas")))
