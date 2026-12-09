from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.models import TipoMovimiento


class AjusteEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    producto_id: Annotated[int, Field(strict=True, gt=0, le=2_147_483_647)]
    cantidad: Annotated[int, Field(strict=True, ge=-2_147_483_648, le=2_147_483_647)]
    motivo: Annotated[str, Field(min_length=1, max_length=255)]


class MovimientoSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    producto_id: int
    usuario_id: int
    tipo: TipoMovimiento
    cantidad: int
    motivo: str | None
    fecha: datetime
    compra_id: int | None
    venta_id: int | None
