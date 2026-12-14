
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Cliente, DetalleVenta, RolUsuario, TipoMovimiento, Usuario, Venta
from app.schemas.venta import VentaEntrada, VentaResumen, VentaSalida
from app.services.stock import bloquear_productos, registrar_movimiento

MAX_ENTERO = 2_147_483_647
MAX_TOTAL = Decimal("9999999999.99")


def nombre_cliente(venta: Venta) -> str:
    if venta.cliente is None:
        return "Consumidor Final"
    return venta.cliente.nombre


def resumen_venta(venta: Venta) -> VentaResumen:
    return VentaResumen(
        id=venta.id,
        fecha=venta.fecha,
        cliente_id=venta.cliente_id,
        cliente_nombre=nombre_cliente(venta),
        vendedor_id=venta.vendedor_id,
        total=venta.total,
    )


def detalle_venta(venta: Venta) -> VentaSalida:
    return VentaSalida(
        **resumen_venta(venta).model_dump(),
        detalles=venta.detalles,
    )


def listar_ventas(db: Session, usuario: Usuario) -> list[VentaResumen]:
    consulta = select(Venta).options(selectinload(Venta.cliente))

    if usuario.rol != RolUsuario.ADMINISTRADOR:
        consulta = consulta.where(Venta.vendedor_id == usuario.id)

    consulta = consulta.order_by(Venta.fecha.desc(), Venta.id.desc())

    return [resumen_venta(venta) for venta in db.scalars(consulta)]


def obtener_venta(db: Session, venta_id: int, usuario: Usuario) -> VentaSalida:
    consulta = (
        select(Venta)
        .where(Venta.id == venta_id)
        .options(
            selectinload(Venta.cliente),
            selectinload(Venta.detalles),
        )
    )

    if usuario.rol != RolUsuario.ADMINISTRADOR:
        consulta = consulta.where(Venta.vendedor_id == usuario.id)

    venta = db.scalar(consulta)

    if venta is None:
        raise HTTPException(404, "Venta no encontrada")

    return detalle_venta(venta)


def crear_venta(
    db: Session,
    datos: VentaEntrada,
    usuario: Usuario,
) -> VentaSalida:
    cantidades: dict[int, int] = {}

    for item in datos.items:
        producto_id = item.producto_id
        cantidades[producto_id] = cantidades.get(producto_id, 0) + item.cantidad

        if cantidades[producto_id] > MAX_ENTERO:
            raise HTTPException(
                400,
                f"La cantidad del producto {producto_id} supera el máximo",
            )

    try:
        if datos.cliente_id is not None:
            cliente = db.scalar(
                select(Cliente)
                .where(Cliente.id == datos.cliente_id)
                .with_for_update(read=True)
                .execution_options(populate_existing=True)
            )

            if cliente is None:
                raise HTTPException(404, "Cliente no encontrado")

            if not cliente.activo:
                raise HTTPException(400, "El cliente está inactivo")

        productos = bloquear_productos(db, cantidades)
        total = Decimal("0.00")

        for producto_id, producto in productos.items():
            if not producto.activo:
                raise HTTPException(
                    400,
                    f"El producto {producto_id} está inactivo",
                )

            if producto.stock_actual < cantidades[producto_id]:
                raise HTTPException(
                    409,
                    f"Stock insuficiente para el producto {producto_id}",
                )

            total += producto.precio * cantidades[producto_id]

        if total > MAX_TOTAL:
            raise HTTPException(
                400,
                "El total de la venta supera el máximo permitido",
            )

        venta = Venta(
            cliente_id=datos.cliente_id,
            vendedor_id=usuario.id,
            total=total,
        )

        db.add(venta)
        db.flush()

        for producto_id, producto in productos.items():
            cantidad = cantidades[producto_id]

            venta.detalles.append(
                DetalleVenta(
                    producto_id=producto_id,
                    cantidad=cantidad,
                    precio_unitario=producto.precio,
                )
            )

            registrar_movimiento(
                db,
                producto,
                usuario_id=usuario.id,
                tipo=TipoMovimiento.SALIDA,
                cantidad=-cantidad,
                venta_id=venta.id,
            )

        db.flush()
        respuesta = detalle_venta(venta)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return respuesta
