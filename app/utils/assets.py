"""Resolución de rutas para recursos durante desarrollo y con PyInstaller."""

from pathlib import Path
import sys


def ruta_recurso(nombre_archivo: str) -> str:
    """Devuelve la ruta absoluta de un archivo ubicado en ``assets``.

    PyInstaller extrae temporalmente los recursos en ``sys._MEIPASS``.
    Durante el desarrollo se toma como base la raíz del proyecto.
    """
    if hasattr(sys, "_MEIPASS"):
        base_dir = Path(sys._MEIPASS)
    else:
        base_dir = Path(__file__).resolve().parents[2]

    return str(base_dir / "assets" / nombre_archivo)
