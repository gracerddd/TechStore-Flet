# Tech Store

Proyecto del curso Desarrollo de Software con Inteligencia Artificial (COA).
Tienda web de productos tecnológicos con Python + Flet.

## Ejecutar
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    python main.py

## Estructura
- main.py — punto de entrada.
- frontend/ — interfaz (pantallas y componentes Flet).
- backend/ — lógica de negocio: carrito, filtros y productos.
- database/ — conexión, migración y consultas de SQLite.
- assets/images/ — imágenes del proyecto.

## Base de datos
Los productos están en `database/tech_store.db` (SQLite). El archivo se crea solo, con los
40 productos de `frontend/catalogo.py` y `database/catalogo_ampliacion.py`, la primera vez que se ejecuta `main.py`. No se sube a Git.

Para editarlos, abre el archivo con DB Browser for SQLite (tabla `productos`) o usa la terminal:

    python -m sqlite3 database/tech_store.db "SELECT id, nombre, precio_centavos FROM productos"
    python -m sqlite3 database/tech_store.db "UPDATE productos SET precio_centavos = 4500 WHERE id = 4"

- Los precios van en centavos: $45.00 se escribe 4500.
- `destacado` es 1 (sí) o 0 (no). `descuento`, `etiqueta` y `precio_anterior_centavos` pueden ser NULL.
- `imagen` es la ruta desde `assets/`, por ejemplo `images/mi_foto.jpg`.
- La tabla `migraciones` recuerda qué productos ya se copiaron: no borres sus filas.
- Recarga la página para ver los cambios.

### Copias de seguridad
    python backup.py

Guarda una copia con fecha en `backups/` (no se sube a Git). Para restaurarla, cierra la tienda y
DB Browser, y reemplaza `database/tech_store.db` por la copia elegida, con ese mismo nombre.
