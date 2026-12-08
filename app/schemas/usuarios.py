from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import require_roles
from app.db.session import get_db
from app.models import EstadoUsuario, RolUsuario, Usuario
from app.schemas.auth import UsuarioOut
from app.schemas.usuario import UsuarioUpdate
from app.services import usuario_service

router = APIRouter(prefix="/usuarios", tags=["usuarios"])

DbSession = Annotated[Session, Depends(get_db)]
AdminUser = Annotated[Usuario, Depends(require_roles(RolUsuario.ADMINISTRADOR))]


@router.get("", response_model=list[UsuarioOut])
def listar(
    _admin: AdminUser,
    db: DbSession,
    estado: EstadoUsuario | None = None,
    rol: RolUsuario | None = None,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
):
    """Solo administrador. Filtrá por `estado=pendiente` para ver quién espera aprobación."""
    return usuario_service.listar_usuarios(db, estado, rol, skip, limit)


@router.get("/{usuario_id}", response_model=UsuarioOut)
def detalle(usuario_id: int, _admin: AdminUser, db: DbSession):
    return usuario_service.obtener_usuario(db, usuario_id)


@router.patch("/{usuario_id}", response_model=UsuarioOut)
def actualizar(usuario_id: int, datos: UsuarioUpdate, admin: AdminUser, db: DbSession):
    """Asigna rol, activa o desactiva. Para activar el usuario debe tener rol."""
    return usuario_service.actualizar_usuario(db, admin, usuario_id, datos)