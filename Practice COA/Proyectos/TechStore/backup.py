"""Crea una copia de seguridad de la base de datos de Tech Store.

Uso, desde la carpeta del proyecto:
    .venv\\Scripts\\python backup.py
"""
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

from database.conexion import RUTA_BD, conectar

# Carpeta donde se guardan las copias: puedes cambiarla por otra ruta.
CARPETA_COPIAS = Path(__file__).resolve().parent / "backups"


def crear_copia():
    """Copia la base de datos y devuelve la ruta de la copia y su número de productos."""
    if not RUTA_BD.exists():
        raise FileNotFoundError("Todavía no existe la base de datos. Ejecuta main.py una vez para crearla.")

    CARPETA_COPIAS.mkdir(parents=True, exist_ok=True)
    fecha = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    ruta_copia = CARPETA_COPIAS / f"tech_store_{fecha}.db"

    with conectar() as original, closing(sqlite3.connect(ruta_copia)) as copia:
        # backup() copia bien aunque la tienda esté abierta; copiar el archivo a mano podría dañarlo.
        original.backup(copia)
        estado = copia.execute("PRAGMA integrity_check").fetchone()[0]
        if estado != "ok":
            raise sqlite3.DatabaseError(f"La copia está dañada: {estado}")
        total = copia.execute("SELECT COUNT(*) FROM productos").fetchone()[0]
    return ruta_copia, total


if __name__ == "__main__":
    try:
        ruta, total_productos = crear_copia()
    except (OSError, sqlite3.Error) as error:
        raise SystemExit(f"No se pudo crear la copia: {error}")
    print(f"Copia creada con {total_productos} productos: {ruta}")
