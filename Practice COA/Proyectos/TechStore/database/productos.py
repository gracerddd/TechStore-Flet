"""Consultas de productos. Devuelven diccionarios con las mismas claves que el catálogo original."""
from database.conexion import conectar


def _a_producto(fila):
    anterior = fila["precio_anterior_centavos"]
    return {
        "id": fila["id"],
        "nombre": fila["nombre"],
        "categoria": fila["categoria"],
        "descripcion": fila["descripcion"],
        "precio": fila["precio_centavos"] / 100,
        "precio_anterior": None if anterior is None else anterior / 100,
        "descuento": fila["descuento"],
        "etiqueta": fila["etiqueta"],
        "destacado": bool(fila["destacado"]),
        "imagen": fila["imagen"],
    }


def consultar_productos():
    with conectar() as conexion:
        filas = conexion.execute("SELECT * FROM productos ORDER BY id").fetchall()
    return [_a_producto(fila) for fila in filas]


def consultar_producto(producto_id):
    with conectar() as conexion:
        # El ? evita la inyección SQL: el valor nunca se mezcla con el texto de la consulta.
        fila = conexion.execute("SELECT * FROM productos WHERE id = ?", (producto_id,)).fetchone()
    return None if fila is None else _a_producto(fila)
