"""Crea la base de datos y aplica cada migración una sola vez."""
from decimal import Decimal

from database.conexion import conectar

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


def _insertar_productos(conexion, productos):
    conexion.executemany(INSERTAR_PRODUCTO, [
        # Sin "id" se envía None, y SQLite asigna el siguiente número libre.
        (p.get("id"), p["nombre"], p["categoria"], p["descripcion"],
         _a_centavos(p["precio"]), _a_centavos(p["precio_anterior"]),
         p["descuento"], p["etiqueta"], int(p["destacado"]), p["imagen"])
        for p in productos
    ])


def _migrar_catalogo_inicial(conexion):
    from frontend.catalogo import CATALOGO_PRODUCTOS

    conexion.execute(CREAR_TABLA_PRODUCTOS)
    _insertar_productos(conexion, CATALOGO_PRODUCTOS)


def _migrar_ampliacion(conexion):
    from database.catalogo_ampliacion import PRODUCTOS_AMPLIACION

    _insertar_productos(conexion, PRODUCTOS_AMPLIACION)


# Se aplican en este orden. Para otro cambio, agrega una nueva al final y no edites las anteriores.
MIGRACIONES = [
    ("001_catalogo_inicial_productos", _migrar_catalogo_inicial),
    ("002_ampliacion_catalogo", _migrar_ampliacion),
]


def inicializar_base_de_datos():
    """Prepara la base de datos. Se puede llamar en cada arranque sin duplicar nada.

    Las migraciones anotadas en la tabla migraciones no se repiten: así se respetan
    los productos que se hayan editado, agregado o borrado.
    """
    with conectar() as conexion:
        conexion.execute("BEGIN IMMEDIATE")
        try:
            conexion.execute(CREAR_TABLA_MIGRACIONES)
            aplicadas = {fila["nombre"] for fila in conexion.execute("SELECT nombre FROM migraciones")}
            for nombre, migrar in MIGRACIONES:
                if nombre not in aplicadas:
                    migrar(conexion)
                    conexion.execute("INSERT INTO migraciones (nombre) VALUES (?)", (nombre,))
            conexion.execute("COMMIT")
        except BaseException:
            conexion.execute("ROLLBACK")  # si algo falla, no queda una migración a medias
            raise
