from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


def _normalizar_documento(valor: str | None) -> str | None:
    if valor is None:
        return None
    valor_limpio = valor.strip()
    return valor_limpio or None


class ClienteCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    nombre: str = Field(..., min_length=1, max_length=150)
    documento: str | None = Field(default=None, max_length=20)
    telefono: str | None = Field(default=None, max_length=30)
    direccion: str | None = Field(default=None, max_length=255)

    @field_validator("documento")
    @classmethod
    def normalizar_documento_create(cls, valor: str | None) -> str | None:
        return _normalizar_documento(valor)


class ClienteUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    nombre: str | None = Field(default=None, min_length=1, max_length=150)
    documento: str | None = Field(default=None, max_length=20)
    telefono: str | None = Field(default=None, max_length=30)
    direccion: str | None = Field(default=None, max_length=255)
    activo: bool | None = None

    @field_validator("documento")
    @classmethod
    def normalizar_documento_update(cls, valor: str | None) -> str | None:
        return _normalizar_documento(valor)

    @model_validator(mode="after")
    def validar_no_nulos(self):
        if "nombre" in self.model_fields_set and self.nombre is None:
            raise ValueError("El nombre no puede ser nulo")
        if "activo" in self.model_fields_set and self.activo is None:
            raise ValueError("El estado activo no puede ser nulo")
        return self


class ClienteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    documento: str | None
    telefono: str | None
    direccion: str | None
    activo: bool