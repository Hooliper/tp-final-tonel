from collections.abc import Iterable
from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import MovimientoStock, Producto, TipoMovimiento
from app.schemas.stock import AjusteEntrada


def bloquear_productos(db: Session, producto_ids: Iterable[int]) -> dict[int, Producto]:
    """Carga y bloquea los productos hasta que termine la transacción."""
    ids = set(producto_ids)
    consulta = (
        select(Producto)
        .where(Producto.id.in_(ids))
        .order_by(Producto.id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    productos = {producto.id: producto for producto in db.scalars(consulta)}
    faltantes = ids - productos.keys()
    if faltantes:
        raise HTTPException(404, f"Producto {min(faltantes)} no encontrado")
    return productos


def registrar_movimiento(
    db: Session,
    producto: Producto,
    *,
    usuario_id: int,
    tipo: TipoMovimiento,
    cantidad: int,
    compra_id: int | None = None,
    venta_id: int | None = None,
    motivo: str | None = None,
) -> MovimientoStock:
    """Actualiza un producto previamente bloqueado y agrega su movimiento."""
    if cantidad == 0:
        raise HTTPException(400, "La cantidad debe ser distinta de cero")

    if tipo == TipoMovimiento.ENTRADA:
        if cantidad < 0 or compra_id is None or venta_id is not None:
            raise HTTPException(400, "Una entrada requiere cantidad positiva y una compra")
        motivo = f"Compra #{compra_id}"
    elif tipo == TipoMovimiento.SALIDA:
        if cantidad > 0 or venta_id is None or compra_id is not None:
            raise HTTPException(400, "Una salida requiere cantidad negativa y una venta")
        motivo = f"Venta #{venta_id}"
    else:
        if compra_id is not None or venta_id is not None:
            raise HTTPException(400, "Un ajuste es independiente de compras y ventas")
        if motivo is None or not motivo.strip():
            raise HTTPException(400, "El motivo del ajuste es obligatorio")
        motivo = motivo.strip()
        if len(motivo) > 255:
            raise HTTPException(400, "El motivo del ajuste admite hasta 255 caracteres")

    nuevo_stock = producto.stock_actual + cantidad
    if nuevo_stock < 0:
        raise HTTPException(409, f"Stock insuficiente para el producto {producto.id}")

    if nuevo_stock > 2_147_483_647:
        raise HTTPException(400, f"El stock del producto {producto.id} supera el máximo")

    producto.stock_actual = nuevo_stock
    movimiento = MovimientoStock(
        producto_id=producto.id,
        usuario_id=usuario_id,
        tipo=tipo,
        cantidad=cantidad,
        compra_id=compra_id,
        venta_id=venta_id,
        motivo=motivo,
    )
    db.add(movimiento)
    return movimiento


def crear_ajuste(db: Session, datos: AjusteEntrada, usuario_id: int) -> MovimientoStock:
    try:
        producto = bloquear_productos(db, [datos.producto_id])[datos.producto_id]
        movimiento = registrar_movimiento(
            db,
            producto,
            usuario_id=usuario_id,
            tipo=TipoMovimiento.AJUSTE,
            cantidad=datos.cantidad,
            motivo=datos.motivo,
        )
        db.commit()
    except Exception:
        db.rollback()
        raise

    return movimiento


def listar_movimientos(
    db: Session,
    producto_id: int | None,
    tipo: TipoMovimiento | None,
    desde: datetime | None,
    hasta: datetime | None,
) -> list[MovimientoStock]:
    if desde is not None and hasta is not None and desde > hasta:
        raise HTTPException(400, "La fecha desde debe ser anterior o igual a hasta")

    consulta = select(MovimientoStock)

    if producto_id is not None:
        consulta = consulta.where(MovimientoStock.producto_id == producto_id)
    if tipo is not None:
        consulta = consulta.where(MovimientoStock.tipo == tipo)
    if desde is not None:
        consulta = consulta.where(MovimientoStock.fecha >= desde)
    if hasta is not None:
        consulta = consulta.where(MovimientoStock.fecha <= hasta)

    consulta = consulta.order_by(MovimientoStock.fecha.desc(), MovimientoStock.id.desc())
    return list(db.scalars(consulta))
