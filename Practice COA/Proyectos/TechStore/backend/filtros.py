import unicodedata

# Opciones de la lista "Ordenar" de la pantalla principal.
ORDENES = ["Relevancia", "Menor precio", "Mayor precio"]


def _normalizar(texto):
    """Pasa a minúsculas y quita tildes, para que "telefono" encuentre "Teléfono"."""
    separado = unicodedata.normalize("NFD", texto.lower().strip())
    return "".join(letra for letra in separado if unicodedata.category(letra) != "Mn")


def filtrar_productos(productos, categoria="Todos", busqueda="", solo_ofertas=False, favoritos=None, orden="Relevancia"):
    """Devuelve los productos que cumplen todos los filtros.

    favoritos: conjunto de ids para mostrar solo esos productos, o None para no filtrar.
    """
    buscado = _normalizar(busqueda)
    resultado = []
    for p in productos:
        texto = _normalizar(f"{p['nombre']} {p['categoria']} {p['descripcion']}")
        if categoria != "Todos" and p["categoria"] != categoria:
            continue
        if buscado not in texto:
            continue
        if solo_ofertas and not p["descuento"]:
            continue
        if favoritos is not None and p["id"] not in favoritos:
            continue
        resultado.append(p)

    if orden == "Menor precio":
        resultado.sort(key=lambda p: p["precio"])
    elif orden == "Mayor precio":
        resultado.sort(key=lambda p: p["precio"], reverse=True)
    return resultado
