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


NIVELES_DE_RAZONAMIENTO = ("minimal", "low", "medium", "high")


def razonamiento_modelo_real() -> str:
    """Cuánto razona Gemini antes de responder. Vacía deja el que trae cada modelo.

    Más razonamiento suele dar mejores respuestas, pero más lentas y caras. Ver
    `docs/comparacion_modelos.md`.
    """
    return _variable("RAZONAMIENTO_GEMINI", "").lower()


def modelo_configurado() -> bool:
    """Dice si hay clave, nunca cuál es."""
    return bool(os.environ.get("GEMINI_API_KEY", "").strip())


def clave_modelo() -> str:
    """Entrega la clave solo cuando se necesita, nunca al importar."""
    clave = os.environ.get("GEMINI_API_KEY", "").strip()
    if not clave:
        raise ConfiguracionIncompleta("Falta la variable de entorno GEMINI_API_KEY.")
    return clave


VARIABLES_DE_GEMINI = ("GEMINI_API_KEY", "MODELO_GEMINI", "RAZONAMIENTO_GEMINI")


def leer_env_local(ruta: Path | None = None) -> list[str]:
    """Toma de `.env` las variables de Gemini que el entorno no trae.

    La usan los comandos que se corren a mano con Gemini, porque no todas las
    consolas cargan el `.env` (fish no entiende `set -a; . ./.env`). Solo toma las
    variables de Gemini, sin cambiar el modelo pedido, y el entorno manda sobre el
    archivo. Devuelve los nombres que tomó, nunca los valores. El servicio no la usa:
    en los contenedores, Compose entrega el `.env`.
    """
    ruta = ruta or RAIZ / ".env"
    if not ruta.is_file():
        return []
    tomadas = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        nombre, signo, valor = linea.partition("=")
        nombre = nombre.strip().removeprefix("export ").strip()
        valor = valor.strip().strip("\"'")
        if signo and nombre in VARIABLES_DE_GEMINI and valor and not _variable(nombre, ""):
            os.environ[nombre] = valor
            tomadas.append(nombre)
    return tomadas


def directorio_indice() -> Path:
    """Carpeta de los índices; cada modelo de embeddings usa una subcarpeta propia."""
    return Path(_variable("DIRECTORIO_INDICE", str(RAIZ / "indice_normas")))
