"""Consultas de productos. Devuelven diccionarios con las mismas claves que el catálogo original."""
from decimal import Decimal

from database.conexion import conectar

# Campos que se pueden modificar y la columna donde se guarda cada uno.
COLUMNAS_EDITABLES = {
    "nombre": "nombre",
    "descripcion": "descripcion",
    "categoria": "categoria",
    "precio": "precio_centavos",
}


def a_centavos(precio):
    if precio is None:
        return None
    centavos = Decimal(str(precio)) * 100
    if centavos != int(centavos):
        raise ValueError(f"El precio {precio} tiene más de dos decimales")
    return int(centavos)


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


def guardar_cambios(producto_id, cambios):
    """Guarda los campos indicados, por ejemplo {"precio": 45.5}. Devuelve False si el id no existe."""
    # Los nombres de columna salen de COLUMNAS_EDITABLES, nunca de lo que envía el usuario.
    asignaciones = ", ".join(f"{COLUMNAS_EDITABLES[campo]} = ?" for campo in cambios)
    valores = [a_centavos(valor) if campo == "precio" else valor for campo, valor in cambios.items()]
    with conectar() as conexion:
        cursor = conexion.execute(f"UPDATE productos SET {asignaciones} WHERE id = ?", (*valores, producto_id))
    return cursor.rowcount == 1
