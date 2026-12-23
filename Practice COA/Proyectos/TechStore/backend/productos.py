from database.productos import consultar_producto, consultar_productos


def obtener_todos_los_productos():
    """Devuelve todos los productos de la base de datos, ordenados por id."""
    return consultar_productos()


def obtener_producto_por_id(producto_id):
    """Devuelve el producto con ese id, o None si no existe."""
    # type() en lugar de isinstance(): en Python, True también cuenta como el entero 1.
    # SQLite solo admite enteros de 64 bits.
    if type(producto_id) is not int or abs(producto_id) >= 2**63:
        return None
    return consultar_producto(producto_id)
