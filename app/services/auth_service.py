from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models import EstadoUsuario, Usuario

MAX_PASSWORD_BYTES = 72

# Se verifica contra este hash cuando el email no existe, para que el tiempo de
# respuesta no revele si el usuario está registrado.
_DUMMY_HASH = hash_password("dummy-password")


def _normalizar_email(email: str) -> str:
    return email.strip().lower()


def registrar_usuario(db: Session, nombre: str, email: str, password: str) -> Usuario:
    email = _normalizar_email(email)
    if db.scalar(select(Usuario.id).where(Usuario.email == email)) is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, detail="El email ya está registrado")

    usuario = Usuario(
        nombre=nombre,
        email=email,
        password_hash=hash_password(password),
        rol=None,
        estado=EstadoUsuario.PENDIENTE,
    )
    db.add(usuario)
    try:
        db.commit()
    except IntegrityError:  # registro simultáneo con el mismo email
        db.rollback()
        raise HTTPException(
            status.HTTP_409_CONFLICT, detail="El email ya está registrado"
        ) from None
    db.refresh(usuario)
    return usuario


def autenticar(db: Session, email: str, password: str) -> Usuario:
    credenciales_invalidas = HTTPException(
        status.HTTP_401_UNAUTHORIZED,
        detail="Email o contraseña incorrectos",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if len(password.encode("utf-8")) > MAX_PASSWORD_BYTES:
        raise credenciales_invalidas

    usuario = db.scalar(select(Usuario).where(Usuario.email == _normalizar_email(email)))
    hash_a_verificar = usuario.password_hash if usuario else _DUMMY_HASH
    password_ok = verify_password(password, hash_a_verificar)

    if usuario is None or not password_ok:
        raise credenciales_invalidas
    if usuario.estado == EstadoUsuario.INACTIVO:
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Usuario inactivo")
    return usuario
