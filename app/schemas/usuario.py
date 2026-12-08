from pydantic import BaseModel, field_validator

from app.models import EstadoUsuario, RolUsuario


class UsuarioUpdate(BaseModel):
    """Todos los campos son opcionales: solo se modifican los enviados (`rol` y/o `estado`)."""

    rol: RolUsuario | None = None
    estado: EstadoUsuario | None = None

    @field_validator("estado")
    @classmethod
    def _estado_permitido(cls, v: EstadoUsuario | None) -> EstadoUsuario | None:
        if v == EstadoUsuario.PENDIENTE:
            raise ValueError("El estado solo puede cambiarse a activo o inactivo")
        return v
