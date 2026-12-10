
from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

EnteroPositivo = Annotated[int, Field(strict=True, gt=0, le=2_147_483_647)]


class ItemVentaEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    producto_id: EnteroPositivo
    cantidad: EnteroPositivo


class VentaEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cliente_id: EnteroPositivo | None = None
    items: Annotated[list[ItemVentaEntrada], Field(min_length=1)]


class DetalleVentaSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    producto_id: int
    cantidad: int
    precio_unitario: Decimal


class VentaResumen(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    fecha: datetime
    cliente_id: int | None
    cliente_nombre: str
    vendedor_id: int
    total: Decimal


class VentaSalida(VentaResumen):
    detalles: list[DetalleVentaSalida]
