from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import EstadoUsuario, RolUsuario, pg_enum

if TYPE_CHECKING:
    from app.models.compra import Compra
    from app.models.movimiento_stock import MovimientoStock
    from app.models.venta import Venta


class Usuario(Base):
    __tablename__ = "usuario"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(180), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    rol: Mapped[RolUsuario | None] = mapped_column(
        pg_enum(RolUsuario, "rol_usuario"),
        nullable=True,
    )
    estado: Mapped[EstadoUsuario] = mapped_column(
        pg_enum(EstadoUsuario, "estado_usuario"),
        nullable=False,
        default=EstadoUsuario.PENDIENTE,
        server_default=text("'pendiente'"),
    )

    compras: Mapped[list[Compra]] = relationship(back_populates="usuario")
    ventas: Mapped[list[Venta]] = relationship(back_populates="vendedor")
    movimientos: Mapped[list[MovimientoStock]] = relationship(back_populates="usuario")
