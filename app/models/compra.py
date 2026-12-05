from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Numeric, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.movimiento_stock import MovimientoStock
    from app.models.producto import Producto
    from app.models.proveedor import Proveedor
    from app.models.usuario import Usuario


class Compra(Base):
    __tablename__ = "compra"
    __table_args__ = (CheckConstraint("total >= 0", name="total_no_negativo"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    proveedor_id: Mapped[int] = mapped_column(
        ForeignKey("proveedor.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    usuario_id: Mapped[int] = mapped_column(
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

    proveedor: Mapped[Proveedor] = relationship(back_populates="compras")
    usuario: Mapped[Usuario] = relationship(back_populates="compras")
    detalles: Mapped[list[DetalleCompra]] = relationship(
        back_populates="compra",
        cascade="all, delete-orphan",
    )
    movimientos: Mapped[list[MovimientoStock]] = relationship(back_populates="compra")


class DetalleCompra(Base):
    __tablename__ = "detalle_compra"
    __table_args__ = (
        CheckConstraint("cantidad > 0", name="cantidad_positiva"),
        CheckConstraint("costo_unitario >= 0", name="costo_no_negativo"),
    )

    compra_id: Mapped[int] = mapped_column(
        ForeignKey("compra.id", ondelete="CASCADE"),
        primary_key=True,
    )
    producto_id: Mapped[int] = mapped_column(
        ForeignKey("producto.id", ondelete="RESTRICT"),
        primary_key=True,
        index=True,
    )
    cantidad: Mapped[int] = mapped_column(nullable=False)
    costo_unitario: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)

    compra: Mapped[Compra] = relationship(back_populates="detalles")
    producto: Mapped[Producto] = relationship(back_populates="detalles_compra")
