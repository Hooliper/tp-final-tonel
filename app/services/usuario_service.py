from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import EstadoUsuario, RolUsuario, Usuario
from app.schemas.usuario import UsuarioUpdate


def listar_usuarios(
    db: Session,
    estado: EstadoUsuario | None,
    rol: RolUsuario | None,
    skip: int,
    limit: int,
) -> list[Usuario]:
    stmt = select(Usuario).order_by(Usuario.id).offset(skip).limit(limit)
    if estado is not None:
        stmt = stmt.where(Usuario.estado == estado)
    if rol is not None:
        stmt = stmt.where(Usuario.rol == rol)
    return list(db.scalars(stmt))


def obtener_usuario(db: Session, usuario_id: int) -> Usuario:
    usuario = db.get(Usuario, usuario_id)
    if usuario is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")
    return usuario


def actualizar_usuario(
    db: Session, actor: Usuario, usuario_id: int, datos: UsuarioUpdate
) -> Usuario:
    usuario = obtener_usuario(db, usuario_id)
    cambios = datos.model_dump(exclude_none=True)
    if not cambios:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="No se enviaron cambios")

    nuevo_rol = cambios.get("rol", usuario.rol)
    nuevo_estado = cambios.get("estado", usuario.estado)

    # Evita que el administrador se bloquee a sí mismo.
    if usuario.id == actor.id and (
        nuevo_rol != RolUsuario.ADMINISTRADOR or nuevo_estado != EstadoUsuario.ACTIVO
    ):
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            detail="No podés quitarte el rol de administrador ni desactivarte",
        )
    if nuevo_estado == EstadoUsuario.ACTIVO and nuevo_rol is None:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            detail="Asigná un rol antes de activar al usuario",
        )

    for campo, valor in cambios.items():
        setattr(usuario, campo, valor)
    db.commit()
    db.refresh(usuario)
    return usuario