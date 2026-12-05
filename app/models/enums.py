import enum

from sqlalchemy import Enum as SAEnum


class RolUsuario(enum.StrEnum):
    ADMINISTRADOR = "administrador"
    VENTAS = "ventas"
    DEPOSITO = "deposito"


class EstadoUsuario(enum.StrEnum):
    PENDIENTE = "pendiente"
    ACTIVO = "activo"
    INACTIVO = "inactivo"


class TipoMovimiento(enum.StrEnum):
    ENTRADA = "entrada"
    SALIDA = "salida"
    AJUSTE = "ajuste"


class EstadoEnvio(enum.StrEnum):
    PENDIENTE = "pendiente"
    EN_CAMINO = "en_camino"
    ENTREGADO = "entregado"
    CANCELADO = "cancelado"


def pg_enum(enum_cls: type[enum.Enum], name: str) -> SAEnum:
    return SAEnum(
        enum_cls,
        name=name,
        values_callable=lambda members: [member.value for member in members],
        native_enum=True,
    )
