from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Compra, DetalleCompra, Proveedor, TipoMovimiento
from app.schemas.compra import CompraEntrada
from app.services.stock import bloquear_productos, registrar_movimiento

MAX_ENTERO = 2_147_483_647
MAX_TOTAL = Decimal("9999999999.99")


def listar_compras(db: Session) -> list[Compra]:
    consulta = select(Compra).order_by(Compra.fecha.desc(), Compra.id.desc())
    return list(db.scalars(consulta))


def obtener_compra(db: Session, compra_id: int) -> Compra:
    compra = db.get(Compra, compra_id, options=(selectinload(Compra.detalles),))
    if compra is None:
        raise HTTPException(404, "Compra no encontrada")
    return compra


def crear_compra(db: Session, datos: CompraEntrada, usuario_id: int) -> Compra:
    cantidades: dict[int, int] = {}
    costos: dict[int, Decimal] = {}

    for item in datos.items:
        producto_id = item.producto_id
        costo = costos.setdefault(producto_id, item.costo_unitario)

        if costo != item.costo_unitario:
            raise HTTPException(400, f"El producto {producto_id} tiene costos distintos")

        cantidades[producto_id] = cantidades.get(producto_id, 0) + item.cantidad
        if cantidades[producto_id] > MAX_ENTERO:
            raise HTTPException(400, f"La cantidad del producto {producto_id} supera el máximo")

    total = sum(
        (cantidad * costos[producto_id] for producto_id, cantidad in cantidades.items()),
        Decimal("0.00"),
    )
    if total > MAX_TOTAL:
        raise HTTPException(400, "El total de la compra supera el máximo permitido")

    try:
        proveedor = db.scalar(
            select(Proveedor)
            .where(Proveedor.id == datos.proveedor_id)
            .with_for_update(read=True)
            .execution_options(populate_existing=True)
        )
        if proveedor is None:
            raise HTTPException(404, "Proveedor no encontrado")
        if not proveedor.activo:
            raise HTTPException(400, "El proveedor está inactivo")

        productos = bloquear_productos(db, cantidades)
        for producto_id, producto in productos.items():
            if not producto.activo:
                raise HTTPException(400, f"El producto {producto_id} está inactivo")
            if producto.stock_actual + cantidades[producto_id] > MAX_ENTERO:
                raise HTTPException(400, f"El stock del producto {producto_id} supera el máximo")

        compra = Compra(proveedor_id=proveedor.id, usuario_id=usuario_id, total=total)
        db.add(compra)
        db.flush()

        for producto_id, producto in productos.items():
            cantidad = cantidades[producto_id]
            compra.detalles.append(
                DetalleCompra(
                    producto_id=producto_id,
                    cantidad=cantidad,
                    costo_unitario=costos[producto_id],
                )
            )
            registrar_movimiento(
                db,
                producto,
                usuario_id=usuario_id,
                tipo=TipoMovimiento.ENTRADA,
                cantidad=cantidad,
                compra_id=compra.id,
            )

        db.commit()
    except Exception:
        db.rollback()
        raise

    return compra
