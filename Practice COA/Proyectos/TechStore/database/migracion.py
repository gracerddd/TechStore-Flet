"""Crea la tabla de productos y copia, una sola vez, el catálogo original."""
from decimal import Decimal

from database.conexion import conectar

MIGRACION_INICIAL = "001_catalogo_inicial_productos"

# Historial de migraciones aplicadas, con su fecha en hora UTC.
CREAR_TABLA_MIGRACIONES = """
CREATE TABLE IF NOT EXISTS migraciones (
    nombre TEXT PRIMARY KEY NOT NULL,
    aplicada_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
)
"""

# Los precios se guardan en centavos enteros ($49.00 -> 4900) para que sean exactos.
CREAR_TABLA_PRODUCTOS = """
CREATE TABLE productos (
    id INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL CHECK (trim(nombre) <> ''),
    categoria TEXT NOT NULL CHECK (trim(categoria) <> ''),
    descripcion TEXT NOT NULL,
    precio_centavos INTEGER NOT NULL
        CHECK (typeof(precio_centavos) = 'integer' AND precio_centavos >= 0),
    precio_anterior_centavos INTEGER
        CHECK (precio_anterior_centavos IS NULL
               OR (typeof(precio_anterior_centavos) = 'integer' AND precio_anterior_centavos >= 0)),
    descuento INTEGER
        CHECK (descuento IS NULL OR (typeof(descuento) = 'integer' AND descuento BETWEEN 1 AND 100)),
    etiqueta TEXT,
    destacado INTEGER NOT NULL DEFAULT 0 CHECK (destacado IN (0, 1)),
    imagen TEXT NOT NULL CHECK (trim(imagen) <> '')
)
"""

INSERTAR_PRODUCTO = """
INSERT INTO productos (id, nombre, categoria, descripcion, precio_centavos,
                       precio_anterior_centavos, descuento, etiqueta, destacado, imagen)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
"""


def _a_centavos(precio):
    if precio is None:
        return None
    centavos = Decimal(str(precio)) * 100
    if centavos != int(centavos):
        raise ValueError(f"El precio {precio} tiene más de dos decimales")
    return int(centavos)


def inicializar_base_de_datos():
    """Prepara la base de datos. Se puede llamar en cada arranque sin duplicar nada.

    Si la migración ya está anotada en la tabla migraciones, no se toca nada: así se
    respetan los productos que se hayan editado, agregado o borrado.
    """
    with conectar() as conexion:
        conexion.execute("BEGIN IMMEDIATE")
        try:
            conexion.execute(CREAR_TABLA_MIGRACIONES)
            aplicada = conexion.execute(
                "SELECT 1 FROM migraciones WHERE nombre = ?", (MIGRACION_INICIAL,)
            ).fetchone()
            if aplicada is None:
                # Único uso del catálogo anterior: sirve de origen de la migración.
                from frontend.catalogo import CATALOGO_PRODUCTOS

                conexion.execute(CREAR_TABLA_PRODUCTOS)
                conexion.executemany(INSERTAR_PRODUCTO, [
                    (p["id"], p["nombre"], p["categoria"], p["descripcion"],
                     _a_centavos(p["precio"]), _a_centavos(p["precio_anterior"]),
                     p["descuento"], p["etiqueta"], int(p["destacado"]), p["imagen"])
                    for p in CATALOGO_PRODUCTOS
                ])
                conexion.execute("INSERT INTO migraciones (nombre) VALUES (?)", (MIGRACION_INICIAL,))
            conexion.execute("COMMIT")
        except BaseException:
            conexion.execute("ROLLBACK")  # si algo falla, no queda una migración a medias
            raise
