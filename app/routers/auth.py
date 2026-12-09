from typing import Annotated

from fastapi import APIRouter, Depends, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.deps import CurrentUser
from app.core.rate_limit import LIMITE_LOGIN, LIMITE_REGISTRO, limiter
from app.core.security import create_access_token
from app.db.session import get_db
from app.schemas.auth import RegistroIn, TokenOut, UsuarioOut
from app.services import auth_service

router = APIRouter(tags=["auth"])

DbSession = Annotated[Session, Depends(get_db)]


@router.post("/registro", response_model=UsuarioOut, status_code=status.HTTP_201_CREATED)
@limiter.limit(LIMITE_REGISTRO)
def registro(request: Request, datos: RegistroIn, db: DbSession):
    """Crea un usuario en estado pendiente y sin rol. Un administrador lo activa."""
    return auth_service.registrar_usuario(db, datos.nombre, datos.email, datos.password)


@router.post("/login", response_model=TokenOut)
@limiter.limit(LIMITE_LOGIN)
def login(request: Request, form: Annotated[OAuth2PasswordRequestForm, Depends()], db: DbSession):
    """`username` es el email. Los usuarios pendientes pueden loguearse; los inactivos no."""
    usuario = auth_service.autenticar(db, form.username, form.password)
    return TokenOut(access_token=create_access_token(usuario.id))


@router.get("/me", response_model=UsuarioOut)
def me(usuario: CurrentUser):
    return usuario
