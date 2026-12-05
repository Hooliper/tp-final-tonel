from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Numeric, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.cliente import Cliente
    from app.models.envio import Envio
    from app.models.movimiento_stock import MovimientoStock
    from app.models.producto import Producto
    from app.models.usuario import Usuario


class Venta(Base):
    __tablename__ = "venta"
    __table_args__ = (CheckConstraint("total >= 0", name="total_no_negativo"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    cliente_id: Mapped[int | None] = mapped_column(
        ForeignKey("cliente.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )
    vendedor_id: Mapped[int] = mapped_column(
        ForeignKey("usuario.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    fecha: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        index=True,
    )
    total: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
        default=Decimal("0.00"),
        server_default=text("0"),
    )

    cliente: Mapped[Cliente | None] = relationship(back_populates="ventas")
    vendedor: Mapped[Usuario] = relationship(back_populates="ventas")
    detalles: Mapped[list[DetalleVenta]] = relationship(
        back_populates="venta",
        cascade="all, delete-orphan",
    )
    envio: Mapped[Envio | None] = relationship(back_populates="venta", uselist=False)
    movimientos: Mapped[list[MovimientoStock]] = relationship(back_populates="venta")


class DetalleVenta(Base):
    __tablename__ = "detalle_venta"
    __table_args__ = (
        CheckConstraint("cantidad > 0", name="cantidad_positiva"),
        CheckConstraint("precio_unitario >= 0", name="precio_no_negativo"),
    )

    venta_id: Mapped[int] = mapped_column(
        ForeignKey("venta.id", ondelete="CASCADE"),
        primary_key=True,
    )
    producto_id: Mapped[int] = mapped_column(
        ForeignKey("producto.id", ondelete="RESTRICT"),
        primary_key=True,
        index=True,
    )
    cantidad: Mapped[int] = mapped_column(nullable=False)
    precio_unitario: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)

    venta: Mapped[Venta] = relationship(back_populates="detalles")
    producto: Mapped[Producto] = relationship(back_populates="detalles_venta")
