from frontend.catalogo import CATALOGO_PRODUCTOS


def obtener_producto_por_id(producto_id):
    """Devuelve el producto del catálogo con ese id, o None si no existe."""
    # type() en lugar de isinstance(): en Python, True también cuenta como el entero 1.
    if type(producto_id) is not int:
        return None
    for producto in CATALOGO_PRODUCTOS:
        if producto["id"] == producto_id:
            return producto
    return None
