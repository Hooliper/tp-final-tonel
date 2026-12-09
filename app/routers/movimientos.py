from typing import Annotated

from fastapi import APIRouter, Depends, Query
from pydantic import AwareDatetime
from sqlalchemy.orm import Session

from app.core.deps import require_roles
from app.db.session import get_db
from app.models import MovimientoStock, RolUsuario, TipoMovimiento, Usuario
from app.schemas.stock import MovimientoSalida
from app.services.stock import listar_movimientos

router = APIRouter(prefix="/movimientos", tags=["stock"])

DbSession = Annotated[Session, Depends(get_db)]
UsuarioStock = Annotated[
    Usuario, Depends(require_roles(RolUsuario.ADMINISTRADOR, RolUsuario.DEPOSITO))
]


@router.get("", response_model=list[MovimientoSalida])
def consultar_movimientos(
    _usuario: UsuarioStock,
    db: DbSession,
    producto_id: Annotated[int | None, Query(gt=0, le=2_147_483_647)] = None,
    tipo: TipoMovimiento | None = None,
    desde: AwareDatetime | None = None,
    hasta: AwareDatetime | None = None,
) -> list[MovimientoStock]:
    """Lista los movimientos del más reciente al más antiguo.

    Los filtros son opcionales y se combinan entre sí. Las fechas se ingresan
    en formato ISO 8601 con zona horaria. Ambos extremos del rango se incluyen.
    """
    return listar_movimientos(db, producto_id, tipo, desde, hasta)
