"""API local de Tech Store: consulta y modifica los productos mediante JSON.

Solo para desarrollo: no tiene autenticación, así que debe usarse únicamente en 127.0.0.1.
Las reglas de los productos están en backend/productos.py; aquí solo se traducen a HTTP.
"""
import sqlite3
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, StrictFloat, StrictInt, StrictStr
from starlette.middleware.trustedhost import TrustedHostMiddleware

from backend.productos import actualizar_producto, obtener_producto_por_id, obtener_todos_los_productos
from database.migracion import inicializar_base_de_datos


class Producto(BaseModel):
    """Datos que devuelve la API."""
    id: int
    nombre: str
    categoria: str
    descripcion: str
    precio: float
    precio_anterior: float | None
    descuento: int | None
    etiqueta: str | None
    destacado: bool
    imagen: str


class CambiosProducto(BaseModel):
    """Campos que se pueden modificar. Solo cambian los que se envían."""
    # extra="forbid" rechaza cualquier otro campo, como id o imagen.
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={"example": {"nombre": "Mouse Inalámbrico", "precio": 45.50}},
    )

    nombre: StrictStr | None = None
    descripcion: StrictStr | None = None
    categoria: StrictStr | None = None
    precio: StrictInt | StrictFloat | None = None


@asynccontextmanager
async def al_iniciar(app: FastAPI):
    inicializar_base_de_datos()
    yield


app = FastAPI(title="Tech Store API", version="0.1.0", lifespan=al_iniciar)
# Solo responde a direcciones locales, aunque otra página web intente usar la API.
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])


@app.exception_handler(sqlite3.OperationalError)
def base_de_datos_no_disponible(request: Request, error: sqlite3.OperationalError):
    return JSONResponse(status_code=503, content={"detail": "La base de datos está ocupada. Inténtalo de nuevo."})


def _o_error_404(producto):
    if producto is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return producto


@app.get("/productos", response_model=list[Producto])
def listar_productos():
    """Devuelve todos los productos."""
    return obtener_todos_los_productos()


@app.get("/productos/{producto_id}", response_model=Producto)
def ver_producto(producto_id: int):
    """Devuelve un producto por su id."""
    return _o_error_404(obtener_producto_por_id(producto_id))


@app.patch("/productos/{producto_id}", response_model=Producto)
def modificar_producto(producto_id: int, cambios: CambiosProducto):
    """Modifica nombre, descripción, categoría o precio, y devuelve el producto actualizado."""
    try:
        # exclude_unset=True conserva solo los campos que envió el cliente.
        producto = actualizar_producto(producto_id, cambios.model_dump(exclude_unset=True))
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    return _o_error_404(producto)
