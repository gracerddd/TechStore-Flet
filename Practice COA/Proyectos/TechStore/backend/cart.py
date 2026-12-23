"""Lógica del carrito de compras.

El carrito es un diccionario {id del producto: cantidad}, por ejemplo {1: 2, 4: 1}.
Cada visitante tiene el suyo, y el nombre y el precio se leen siempre de la base de datos.

Las funciones que cambian el carrito devuelven True si lo lograron, o False si la
operación no es válida; en ese caso el carrito queda como estaba.
"""
from decimal import Decimal

from backend.productos import obtener_producto_por_id


def crear_carrito():
    return {}


def _precio_decimal(producto):
    """Devuelve el precio como Decimal (suma dinero sin errores), o None si no es válido."""
    precio = producto["precio"]
    if type(precio) not in (int, float, Decimal):
        return None
    precio = Decimal(str(precio))
    if not precio.is_finite() or precio < 0:
        return None
    return precio


def agregar_producto(carrito, producto_id, cantidad=1):
    """Agrega un producto; si ya estaba en el carrito, acumula la cantidad."""
    producto = obtener_producto_por_id(producto_id)
    if producto is None or _precio_decimal(producto) is None:
        return False
    if type(cantidad) is not int or cantidad < 1:
        return False
    carrito[producto_id] = carrito.get(producto_id, 0) + cantidad
    return True


def _esta_en_carrito(carrito, producto_id):
    return type(producto_id) is int and producto_id in carrito


def aumentar_cantidad(carrito, producto_id):
    if not _esta_en_carrito(carrito, producto_id):
        return False
    carrito[producto_id] += 1
    return True


def disminuir_cantidad(carrito, producto_id):
    """Resta una unidad. La cantidad mínima es 1: para quitarlo se usa eliminar_producto."""
    if not _esta_en_carrito(carrito, producto_id) or carrito[producto_id] <= 1:
        return False
    carrito[producto_id] -= 1
    return True


def eliminar_producto(carrito, producto_id):
    if not _esta_en_carrito(carrito, producto_id):
        return False
    del carrito[producto_id]
    return True


def vaciar_carrito(carrito):
    carrito.clear()


def obtener_articulos(carrito):
    """Devuelve los datos de cada fila del carrito: id, nombre, precio, cantidad y subtotal."""
    articulos = []
    for producto_id, cantidad in carrito.items():
        producto = obtener_producto_por_id(producto_id)
        if producto is None:
            continue  # se borró de la base de datos mientras estaba en el carrito
        precio = _precio_decimal(producto)
        articulos.append({
            "id": producto_id,
            "nombre": producto["nombre"],
            "precio": precio,
            "cantidad": cantidad,
            "subtotal": precio * cantidad,
        })
    return articulos


def calcular_total(carrito):
    return sum((articulo["subtotal"] for articulo in obtener_articulos(carrito)), Decimal("0"))


def contar_unidades(carrito):
    return sum(articulo["cantidad"] for articulo in obtener_articulos(carrito))
