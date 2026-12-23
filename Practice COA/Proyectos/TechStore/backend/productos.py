from decimal import Decimal

from database.productos import COLUMNAS_EDITABLES, consultar_producto, consultar_productos, guardar_cambios

# Categorías de la tienda, en el orden de los botones. Sus iconos están en frontend/home_view.py.
CATEGORIAS = ["Laptops", "Celulares", "Audio", "Accesorios", "PCs", "Componentes", "Monitores", "Gaming"]

PRECIO_MAXIMO = 1_000_000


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


def _validar_texto(campo, valor):
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError(f"El campo {campo} debe ser un texto y no puede estar vacío")
    return valor.strip()


def _validar_precio(precio):
    if type(precio) not in (int, float, Decimal):
        raise ValueError("El precio debe ser un número")
    # Esta comparación también rechaza NaN e infinito.
    if not 0 <= precio <= PRECIO_MAXIMO:
        raise ValueError(f"El precio debe estar entre 0 y {PRECIO_MAXIMO}")
    if Decimal(str(precio)) != round(Decimal(str(precio)), 2):
        raise ValueError("El precio no puede tener más de dos decimales")
    return precio


def actualizar_producto(producto_id, cambios):
    """Modifica los campos indicados y devuelve el producto actualizado, o None si no existe.

    Si algún dato no es válido lanza ValueError y no guarda ningún cambio.
    """
    if not cambios:
        raise ValueError("Indica al menos un campo para modificar")
    validados = {}
    for campo, valor in cambios.items():
        if campo not in COLUMNAS_EDITABLES:
            raise ValueError(f"El campo {campo} no se puede modificar")
        validados[campo] = _validar_precio(valor) if campo == "precio" else _validar_texto(campo, valor)
    if validados.get("categoria", CATEGORIAS[0]) not in CATEGORIAS:
        raise ValueError(f"La categoría debe ser una de estas: {', '.join(CATEGORIAS)}")

    if obtener_producto_por_id(producto_id) is None or not guardar_cambios(producto_id, validados):
        return None
    return obtener_producto_por_id(producto_id)
