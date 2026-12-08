from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models import EstadoUsuario, RolUsuario

MAX_PASSWORD_BYTES = 72  # límite de bcrypt


class RegistroIn(BaseModel):
    nombre: str = Field(min_length=1, max_length=255)
    email: EmailStr = Field(max_length=180)
    password: str = Field(min_length=8)

    @field_validator("nombre")
    @classmethod
    def _nombre_sin_espacios(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("El nombre no puede estar vacío")
        return v

    @field_validator("password")
    @classmethod
    def _password_max_bytes(cls, v: str) -> str:
        if len(v.encode("utf-8")) > MAX_PASSWORD_BYTES:
            raise ValueError("La contraseña no puede superar los 72 bytes")
        return v


class UsuarioOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    email: EmailStr
    rol: RolUsuario | None
    estado: EstadoUsuario


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
