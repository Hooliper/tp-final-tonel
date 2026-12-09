from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_serializer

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
    fecha: datetime = Field(examples=["2026-12-09T19:26:13.926-03:00"])
    total: Decimal

    @field_serializer("fecha", when_used="json")
    def serializar_fecha(self, fecha: datetime) -> str:
        zona_argentina = timezone(timedelta(hours=-3))
        return fecha.astimezone(zona_argentina).isoformat()


class CompraSalida(CompraResumen):
    detalles: list[DetalleCompraSalida]
