from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.models.enums import EstadoEnvio


def _normalizar_direccion(valor: str) -> str:
    limpia = valor.strip()
    if not limpia:
        raise ValueError("La dirección no puede estar vacía")
    if len(limpia) > 255:
        raise ValueError("La dirección no puede superar los 255 caracteres")
    return limpia

class EnvioCreate(BaseModel):
    direccion: str = Field(..., min_length=1, max_length=255)

    @field_validator("direccion")
    @classmethod
    def validar_direccion(cls, valor: str) -> str:
        return _normalizar_direccion(valor)


class EnvioUpdate(BaseModel):
    estado: EstadoEnvio | None = None
    direccion: str | None = Field(default=None, min_length=1, max_length=255)

    @field_validator("direccion")
    @classmethod
    def validar_direccion(cls, valor: str | None) -> str | None:
        if valor is None:
            return None
        return _normalizar_direccion(valor)

    @model_validator(mode="after")
    def validar_al_menos_un_campo(self) -> "EnvioUpdate":
        if self.estado is None and self.direccion is None:
            raise ValueError("Debe enviar al menos un campo para actualizar")
        return self


class EnvioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    venta_id: int
    direccion: str
    estado: EstadoEnvio