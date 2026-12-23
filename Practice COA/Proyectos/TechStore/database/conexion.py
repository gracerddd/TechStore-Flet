import sqlite3
from contextlib import contextmanager
from pathlib import Path

# Archivo de la base de datos: se crea solo la primera vez que se ejecuta main.py.
RUTA_BD = Path(__file__).resolve().parent / "tech_store.db"


@contextmanager
def conectar():
    """Abre la base de datos y la cierra siempre al terminar el bloque with."""
    # isolation_level=None: las transacciones se escriben a mano (ver migracion.py).
    conexion = sqlite3.connect(RUTA_BD, isolation_level=None)
    conexion.row_factory = sqlite3.Row  # permite leer las columnas por su nombre
    try:
        yield conexion
    finally:
        conexion.close()
