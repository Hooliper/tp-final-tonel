from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.categoria import Categoria
    from app.models.compra import DetalleCompra
    from app.models.movimiento_stock import MovimientoStock
    from app.models.venta import DetalleVenta


class Producto(Base):
    __tablename__ = "producto"
    __table_args__ = (
        CheckConstraint("precio >= 0", name="precio_no_negativo"),
        CheckConstraint("stock_actual >= 0", name="stock_actual_no_negativo"),
        CheckConstraint("stock_minimo >= 0", name="stock_minimo_no_negativo"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(String(150), nullable=False)
    precio: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    stock_actual: Mapped[int] = mapped_column(nullable=False, default=0, server_default=text("0"))
    stock_minimo: Mapped[int] = mapped_column(nullable=False, default=0, server_default=text("0"))
    activo: Mapped[bool] = mapped_column(nullable=False, default=True, server_default=text("true"))
    categoria_id: Mapped[int] = mapped_column(
        ForeignKey("categoria.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    categoria: Mapped[Categoria] = relationship(back_populates="productos")
    detalles_compra: Mapped[list[DetalleCompra]] = relationship(back_populates="producto")
    detalles_venta: Mapped[list[DetalleVenta]] = relationship(back_populates="producto")
    movimientos: Mapped[list[MovimientoStock]] = relationship(back_populates="producto")
