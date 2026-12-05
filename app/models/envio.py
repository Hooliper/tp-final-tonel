from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import EstadoEnvio, pg_enum

if TYPE_CHECKING:
    from app.models.venta import Venta


class Envio(Base):
    __tablename__ = "envio"

    venta_id: Mapped[int] = mapped_column(
        ForeignKey("venta.id", ondelete="CASCADE"),
        primary_key=True,
    )
    direccion: Mapped[str] = mapped_column(String(255), nullable=False)
    estado: Mapped[EstadoEnvio] = mapped_column(
        pg_enum(EstadoEnvio, "estado_envio"),
        nullable=False,
        default=EstadoEnvio.PENDIENTE,
        server_default=text("'pendiente'"),
    )

    venta: Mapped[Venta] = relationship(back_populates="envio")
