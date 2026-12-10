from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

EnteroPositivo = Annotated[int, Field(strict=True, gt=0, le=2_147_483_647)]
CostoUnitario = Annotated[Decimal, Field(ge=0, max_digits=12, decimal_places=2)]


class ItemCompraEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    producto_id: EnteroPositivo
    cantidad: EnteroPositivo
    costo_unitario: CostoUnitario


class CompraEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    proveedor_id: EnteroPositivo
    items: Annotated[list[ItemCompraEntrada], Field(min_length=1)]


class DetalleCompraSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    producto_id: int
    cantidad: int
    costo_unitario: Decimal


class CompraResumen(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    proveedor_id: int
    usuario_id: int
    fecha: datetime
    total: Decimal


class CompraSalida(CompraResumen):
    detalles: list[DetalleCompraSalida]
