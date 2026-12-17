from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


# --- CATEGORÍAS ---
class CategoriaCreate(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=100)


class CategoriaUpdate(BaseModel):
    nombre: str | None = Field(None, min_length=1, max_length=100)


class CategoriaResponse(BaseModel):
    id: int
    nombre: str

    model_config = ConfigDict(from_attributes=True)


# --- PROVEEDORES ---
class ProveedorCreate(BaseModel):
    razon_social: str = Field(..., min_length=1, max_length=150)
    contacto: str | None = None
    telefono: str | None = None
    email: str | None = None
    direccion: str | None = None
    activo: bool = True


class ProveedorUpdate(BaseModel):
    razon_social: str | None = Field(None, min_length=1, max_length=150)
    contacto: str | None = None
    telefono: str | None = None
    email: str | None = None
    direccion: str | None = None
    activo: bool | None = None


class ProveedorResponse(BaseModel):
    id: int
    razon_social: str
    contacto: str | None = None
    telefono: str | None = None
    email: str | None = None
    direccion: str | None = None
    activo: bool

    model_config = ConfigDict(from_attributes=True)


# --- PRODUCTOS ---
class ProductoCreate(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=150)
    precio: Decimal = Field(..., gt=0, decimal_places=2)
    stock_minimo: int = Field(0, ge=0)
    categoria_id: int
    activo: bool = True


class ProductoUpdate(BaseModel):
    nombre: str | None = Field(None, min_length=1, max_length=150)
    precio: Decimal | None = Field(None, gt=0, decimal_places=2)
    stock_minimo: int | None = Field(None, ge=0)
    categoria_id: int | None = None
    activo: bool | None = None


class ProductoResponse(BaseModel):
    id: int
    nombre: str
    precio: Decimal
    stock_actual: int
    stock_minimo: int
    activo: bool
    categoria_id: int

    model_config = ConfigDict(from_attributes=True)