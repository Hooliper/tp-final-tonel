from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.deps import require_roles
from app.db.session import get_db
from app.models import MovimientoStock, RolUsuario, Usuario
from app.schemas.stock import AjusteEntrada, MovimientoSalida
from app.services.stock import crear_ajuste

router = APIRouter(prefix="/ajustes", tags=["stock"])

DbSession = Annotated[Session, Depends(get_db)]
UsuarioAjustes = Annotated[
    Usuario, Depends(require_roles(RolUsuario.ADMINISTRADOR, RolUsuario.DEPOSITO))
]


@router.post("", response_model=MovimientoSalida, status_code=status.HTTP_201_CREATED)
def registrar_ajuste(
    datos: AjusteEntrada, usuario: UsuarioAjustes, db: DbSession
) -> MovimientoStock:
    """Ajusta el stock de un producto y registra el motivo y el usuario.

    Una cantidad positiva suma unidades y una negativa las resta.
    La cantidad debe ser distinta de cero. Si el ajuste dejaría stock
    negativo, devuelve 409.
    """
    return crear_ajuste(db, datos, usuario.id)
