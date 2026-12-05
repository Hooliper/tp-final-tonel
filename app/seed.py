from sqlalchemy import select

from app.core.config import get_settings
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import EstadoUsuario, RolUsuario, Usuario


def main() -> None:
    settings = get_settings()

    with SessionLocal() as db:
        existing = db.scalar(select(Usuario).where(Usuario.email == settings.admin_email))
        if existing is not None:
            print(f"Usuario admin ya existe: {settings.admin_email}")
            return

        admin = Usuario(
            nombre="Administrador",
            email=settings.admin_email,
            password_hash=hash_password(settings.admin_password),
            rol=RolUsuario.ADMINISTRADOR,
            estado=EstadoUsuario.ACTIVO,
        )
        db.add(admin)
        db.commit()
        print(f"Usuario admin creado: {settings.admin_email}")


if __name__ == "__main__":
    main()
