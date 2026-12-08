from pydantic import BaseModel, field_validator

from app.models import EstadoUsuario, RolUsuario


class UsuarioUpdate(BaseModel):
    """Todos los campos son opcionales: solo se modifican los enviados."""

    nombre: str | None = None
    rol: RolUsuario | None = None
    estado: EstadoUsuario | None = None

    @field_validator("nombre")
    @classmethod
    def _nombre_valido(cls, v: str | None) -> str | None:
        if v is None:
            return v
        v = v.strip()
        if not v or len(v) > 255:
            raise ValueError("El nombre debe tener entre 1 y 255 caracteres")
        return v

    @field_validator("estado")
    @classmethod
    def _estado_permitido(cls, v: EstadoUsuario | None) -> EstadoUsuario | None:
        if v == EstadoUsuario.PENDIENTE:
            raise ValueError("El estado solo puede cambiarse a activo o inactivo")
        return v