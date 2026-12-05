from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import TipoMovimiento, pg_enum

if TYPE_CHECKING:
    from app.models.compra import Compra
    from app.models.producto import Producto
    from app.models.usuario import Usuario
    from app.models.venta import Venta


class MovimientoStock(Base):
    __tablename__ = "movimiento_stock"
    __table_args__ = (CheckConstraint("cantidad <> 0", name="cantidad_distinta_de_cero"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    producto_id: Mapped[int] = mapped_column(
        ForeignKey("producto.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuario.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    tipo: Mapped[TipoMovimiento] = mapped_column(
        pg_enum(TipoMovimiento, "tipo_movimiento"),
        nullable=False,
    )
    cantidad: Mapped[int] = mapped_column(nullable=False)
    venta_id: Mapped[int | None] = mapped_column(
        ForeignKey("venta.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )
    compra_id: Mapped[int | None] = mapped_column(
        ForeignKey("compra.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )
    motivo: Mapped[str | None] = mapped_column(String(255), nullable=True)
    fecha: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        index=True,
    )

    producto: Mapped[Producto] = relationship(back_populates="movimientos")
    usuario: Mapped[Usuario] = relationship(back_populates="movimientos")
    venta: Mapped[Venta | None] = relationship(back_populates="movimientos")
    compra: Mapped[Compra | None] = relationship(back_populates="movimientos")
