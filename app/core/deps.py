from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import get_db
from app.models import EstadoUsuario, RolUsuario, Usuario

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

_CREDENCIALES_INVALIDAS = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Credenciales inválidas",
    headers={"WWW-Authenticate": "Bearer"},
)


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> Usuario:
    user_id = decode_access_token(token)
    if user_id is None:
        raise _CREDENCIALES_INVALIDAS

    user = db.get(Usuario, user_id)
    if user is None:
        raise _CREDENCIALES_INVALIDAS
    if user.estado == EstadoUsuario.INACTIVO:
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Usuario inactivo")
    return user


def get_current_active_user(
    user: Annotated[Usuario, Depends(get_current_user)],
) -> Usuario:
    if user.estado != EstadoUsuario.ACTIVO:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            detail="Cuenta pendiente de aprobación",
        )
    return user


def require_roles(*roles: RolUsuario) -> Callable[..., Usuario]:
    def checker(user: Annotated[Usuario, Depends(get_current_active_user)]) -> Usuario:
        if user.rol is None or user.rol not in roles:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN,
                detail="No tenés permisos para esta acción",
            )
        return user

    return checker


CurrentUser = Annotated[Usuario, Depends(get_current_user)]
ActiveUser = Annotated[Usuario, Depends(get_current_active_user)]
