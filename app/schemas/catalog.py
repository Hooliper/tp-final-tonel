from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator

# Numeric(12, 2) en la base: hasta 10 dígitos enteros y 2 decimales.
PRECIO_MAX_DIGITS = 12
PRECIO_DECIMAL_PLACES = 2


def _validar_no_nulos(modelo: BaseModel, campos: tuple[str, ...]) -> None:
    """Rechaza `null` explícito en campos que la base define como NOT NULL."""
    for campo in campos:
        if campo in modelo.model_fields_set and getattr(modelo, campo) is None:
            raise ValueError(f"El campo '{campo}' no puede ser nulo")


# --- CATEGORÍAS ---
class CategoriaCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nombre: str = Field(..., min_length=1, max_length=100)


class CategoriaUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nombre: str | None = Field(None, min_length=1, max_length=100)

    @model_validator(mode="after")
    def validar_no_nulos(self):
        _validar_no_nulos(self, ("nombre",))
        return self


class CategoriaResponse(BaseModel):
    id: int
    nombre: str

    model_config = ConfigDict(from_attributes=True)


# --- PROVEEDORES ---
class ProveedorCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    razon_social: str = Field(..., min_length=1, max_length=150)
    contacto: str = Field(..., min_length=1, max_length=150)
    telefono: str | None = Field(None, max_length=30)
    email: str | None = Field(None, max_length=180)
    direccion: str | None = Field(None, max_length=255)
    activo: bool = True


class ProveedorUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    razon_social: str | None = Field(None, min_length=1, max_length=150)
    contacto: str | None = Field(None, min_length=1, max_length=150)
    telefono: str | None = Field(None, max_length=30)
    email: str | None = Field(None, max_length=180)
    direccion: str | None = Field(None, max_length=255)
    activo: bool | None = None

    @model_validator(mode="after")
    def validar_no_nulos(self):
        _validar_no_nulos(self, ("razon_social", "contacto", "activo"))
        return self


class ProveedorResponse(BaseModel):
    id: int
    razon_social: str
    contacto: str
    telefono: str | None = None
    email: str | None = None
    direccion: str | None = None
    activo: bool

    model_config = ConfigDict(from_attributes=True)


# --- PRODUCTOS ---
class ProductoCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nombre: str = Field(..., min_length=1, max_length=150)
    precio: Decimal = Field(
        ...,
        gt=0,
        max_digits=PRECIO_MAX_DIGITS,
        decimal_places=PRECIO_DECIMAL_PLACES,
    )
    stock_minimo: int = Field(0, ge=0)
    categoria_id: int
    activo: bool = True


class ProductoUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nombre: str | None = Field(None, min_length=1, max_length=150)
    precio: Decimal | None = Field(
        None,
        gt=0,
        max_digits=PRECIO_MAX_DIGITS,
        decimal_places=PRECIO_DECIMAL_PLACES,
    )
    stock_minimo: int | None = Field(None, ge=0)
    categoria_id: int | None = None
    activo: bool | None = None

    @model_validator(mode="after")
    def validar_no_nulos(self):
        _validar_no_nulos(self, ("nombre", "precio", "stock_minimo", "categoria_id", "activo"))
        return self


class ProductoResponse(BaseModel):
    id: int
    nombre: str
    precio: Decimal
    stock_actual: int
    stock_minimo: int
    activo: bool
    categoria_id: int

    model_config = ConfigDict(from_attributes=True)
