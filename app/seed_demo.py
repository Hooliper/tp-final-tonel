from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import (
    Categoria,
    Cliente,
    Compra,
    DetalleCompra,
    DetalleVenta,
    Envio,
    EstadoEnvio,
    EstadoUsuario,
    MovimientoStock,
    Producto,
    Proveedor,
    RolUsuario,
    TipoMovimiento,
    Usuario,
    Venta,
)


def _get_or_create_usuario(
    db: Session,
    *,
    nombre: str,
    email: str,
    password: str,
    rol: RolUsuario | None,
    estado: EstadoUsuario,
) -> tuple[Usuario, bool]:
    normalized_email = email.strip().lower()
    existing = db.scalar(select(Usuario).where(Usuario.email == normalized_email))
    if existing is not None:
        return existing, False

    usuario = Usuario(
        nombre=nombre,
        email=normalized_email,
        password_hash=hash_password(password),
        rol=rol,
        estado=estado,
    )
    db.add(usuario)
    db.flush()
    return usuario, True


def _get_or_create_categoria(db: Session, nombre: str) -> tuple[Categoria, bool]:
    existing = db.scalar(select(Categoria).where(Categoria.nombre == nombre))
    if existing is not None:
        return existing, False

    categoria = Categoria(nombre=nombre)
    db.add(categoria)
    db.flush()
    return categoria, True


def _get_or_create_proveedor(
    db: Session,
    *,
    razon_social: str,
    contacto: str,
    telefono: str | None,
    email: str | None,
    direccion: str | None,
    activo: bool,
) -> tuple[Proveedor, bool]:
    existing = db.scalar(select(Proveedor).where(Proveedor.razon_social == razon_social))
    if existing is not None:
        return existing, False

    proveedor = Proveedor(
        razon_social=razon_social,
        contacto=contacto,
        telefono=telefono,
        email=email,
        direccion=direccion,
        activo=activo,
    )
    db.add(proveedor)
    db.flush()
    return proveedor, True


def _get_or_create_producto(
    db: Session,
    *,
    nombre: str,
    precio: Decimal,
    stock_actual: int,
    stock_minimo: int,
    activo: bool,
    categoria_id: int,
) -> tuple[Producto, bool]:
    existing = db.scalar(select(Producto).where(Producto.nombre == nombre))
    if existing is not None:
        return existing, False

    producto = Producto(
        nombre=nombre,
        precio=precio,
        stock_actual=stock_actual,
        stock_minimo=stock_minimo,
        activo=activo,
        categoria_id=categoria_id,
    )
    db.add(producto)
    db.flush()
    return producto, True


def _get_or_create_cliente(
    db: Session,
    *,
    nombre: str,
    documento: str | None,
    telefono: str | None,
    direccion: str | None,
    activo: bool,
) -> tuple[Cliente, bool]:
    if documento is not None:
        existing = db.scalar(select(Cliente).where(Cliente.documento == documento))
        if existing is not None:
            return existing, False

    cliente = Cliente(
        nombre=nombre,
        documento=documento,
        telefono=telefono,
        direccion=direccion,
        activo=activo,
    )
    db.add(cliente)
    db.flush()
    return cliente, True


def _crear_compra_demo(
    db: Session,
    *,
    proveedor: Proveedor,
    usuario: Usuario,
    items: list[tuple[Producto, int, Decimal]],
) -> Compra | None:
    total = sum((cantidad * costo for _, cantidad, costo in items), Decimal("0.00"))
    existing = db.scalar(
        select(Compra).where(
            Compra.proveedor_id == proveedor.id,
            Compra.usuario_id == usuario.id,
            Compra.total == total,
        )
    )
    if existing is not None:
        return None

    compra = Compra(
        proveedor_id=proveedor.id,
        usuario_id=usuario.id,
        total=total,
    )
    db.add(compra)
    db.flush()

    for producto, cantidad, costo_unitario in items:
        db.add(
            DetalleCompra(
                compra_id=compra.id,
                producto_id=producto.id,
                cantidad=cantidad,
                costo_unitario=costo_unitario,
            )
        )
        producto.stock_actual += cantidad
        db.add(
            MovimientoStock(
                producto_id=producto.id,
                usuario_id=usuario.id,
                tipo=TipoMovimiento.ENTRADA,
                cantidad=cantidad,
                compra_id=compra.id,
                motivo=f"Compra #{compra.id}",
            )
        )

    db.flush()
    return compra


def _crear_venta_demo(
    db: Session,
    *,
    cliente: Cliente | None,
    vendedor: Usuario,
    items: list[tuple[Producto, int, Decimal]],
    envio_data: tuple[str, EstadoEnvio] | None = None,
) -> Venta | None:
    total = sum((cantidad * precio for _, cantidad, precio in items), Decimal("0.00"))
    existing = db.scalar(
        select(Venta).where(
            Venta.cliente_id == (cliente.id if cliente else None),
            Venta.vendedor_id == vendedor.id,
            Venta.total == total,
        )
    )
    if existing is not None:
        return None

    venta = Venta(
        cliente_id=cliente.id if cliente else None,
        vendedor_id=vendedor.id,
        total=total,
    )
    db.add(venta)
    db.flush()

    for producto, cantidad, precio_unitario in items:
        db.add(
            DetalleVenta(
                venta_id=venta.id,
                producto_id=producto.id,
                cantidad=cantidad,
                precio_unitario=precio_unitario,
            )
        )
        if producto.stock_actual >= cantidad:
            producto.stock_actual -= cantidad
        db.add(
            MovimientoStock(
                producto_id=producto.id,
                usuario_id=vendedor.id,
                tipo=TipoMovimiento.SALIDA,
                cantidad=-cantidad,
                venta_id=venta.id,
                motivo=f"Venta #{venta.id}",
            )
        )

    if envio_data is not None:
        direccion, estado_envio = envio_data
        db.add(
            Envio(
                venta_id=venta.id,
                direccion=direccion,
                estado=estado_envio,
            )
        )

    db.flush()
    return venta


def main() -> None:
    created_counts = {
        "usuarios": 0,
        "categorias": 0,
        "proveedores": 0,
        "productos": 0,
        "clientes": 0,
        "compras": 0,
        "ventas": 0,
    }

    with SessionLocal() as db:
        vendedor, created = _get_or_create_usuario(
            db,
            nombre="Vendedor Demo",
            email="ventas@tonel.com",
            password="ventas1234",
            rol=RolUsuario.VENTAS,
            estado=EstadoUsuario.ACTIVO,
        )
        if created:
            created_counts["usuarios"] += 1

        deposito, created = _get_or_create_usuario(
            db,
            nombre="Deposito Demo",
            email="deposito@tonel.com",
            password="deposito1234",
            rol=RolUsuario.DEPOSITO,
            estado=EstadoUsuario.ACTIVO,
        )
        if created:
            created_counts["usuarios"] += 1

        _, created = _get_or_create_usuario(
            db,
            nombre="Usuario Pendiente",
            email="pendiente@tonel.com",
            password="pendiente1234",
            rol=None,
            estado=EstadoUsuario.PENDIENTE,
        )
        if created:
            created_counts["usuarios"] += 1

        vinos, created = _get_or_create_categoria(db, "Vinos")
        if created:
            created_counts["categorias"] += 1

        cervezas, created = _get_or_create_categoria(db, "Cervezas")
        if created:
            created_counts["categorias"] += 1

        destilados, created = _get_or_create_categoria(db, "Destilados")
        if created:
            created_counts["categorias"] += 1

        prov_bodega, created = _get_or_create_proveedor(
            db,
            razon_social="Bodegas del Sur SA",
            contacto="Lucia Gomez",
            telefono="3764112233",
            email="ventas@bodegasdelsur.com.ar",
            direccion="Av. Uruguay 2450, Posadas",
            activo=True,
        )
        if created:
            created_counts["proveedores"] += 1

        prov_cervecera, created = _get_or_create_proveedor(
            db,
            razon_social="Cerveceria Litoral SRL",
            contacto="Martin Rivas",
            telefono="3764445566",
            email="pedidos@cervecerialitoral.com.ar",
            direccion="Ruta 12 Km 7, Garupa",
            activo=True,
        )
        if created:
            created_counts["proveedores"] += 1

        _, created = _get_or_create_proveedor(
            db,
            razon_social="Distribuidora Inactiva SA",
            contacto="Carlos Perez",
            telefono=None,
            email=None,
            direccion=None,
            activo=False,
        )
        if created:
            created_counts["proveedores"] += 1

        malbec, created = _get_or_create_producto(
            db,
            nombre="Malbec Reserva 750ml",
            precio=Decimal("12500.00"),
            stock_actual=24,
            stock_minimo=6,
            activo=True,
            categoria_id=vinos.id,
        )
        if created:
            created_counts["productos"] += 1

        ipa, created = _get_or_create_producto(
            db,
            nombre="IPA Artesanal Lata 473ml",
            precio=Decimal("3200.00"),
            stock_actual=4,
            stock_minimo=10,
            activo=True,
            categoria_id=cervezas.id,
        )
        if created:
            created_counts["productos"] += 1

        gin, created = _get_or_create_producto(
            db,
            nombre="Gin Botanico 700ml",
            precio=Decimal("18900.00"),
            stock_actual=15,
            stock_minimo=4,
            activo=True,
            categoria_id=destilados.id,
        )
        if created:
            created_counts["productos"] += 1

        _, created = _get_or_create_producto(
            db,
            nombre="Vino Dulce Discontinuado",
            precio=Decimal("6500.00"),
            stock_actual=0,
            stock_minimo=2,
            activo=False,
            categoria_id=vinos.id,
        )
        if created:
            created_counts["productos"] += 1

        cliente_ana, created = _get_or_create_cliente(
            db,
            nombre="Ana Fernandez",
            documento="30111222",
            telefono="3764550011",
            direccion="Colon 1840, Posadas",
            activo=True,
        )
        if created:
            created_counts["clientes"] += 1

        _, created = _get_or_create_cliente(
            db,
            nombre="Cliente Inactivo Demo",
            documento="20999888",
            telefono="3764009988",
            direccion="San Lorenzo 520, Posadas",
            activo=False,
        )
        if created:
            created_counts["clientes"] += 1

        compra_demo = _crear_compra_demo(
            db,
            proveedor=prov_bodega,
            usuario=deposito,
            items=[
                (malbec, 12, Decimal("8200.00")),
                (gin, 6, Decimal("12500.00")),
            ],
        )
        if compra_demo is not None:
            created_counts["compras"] += 1

        venta_con_envio_pendiente = _crear_venta_demo(
            db,
            cliente=cliente_ana,
            vendedor=vendedor,
            items=[
                (malbec, 2, Decimal("12500.00")),
                (gin, 1, Decimal("18900.00")),
            ],
            envio_data=("Colon 1840, Posadas", EstadoEnvio.PENDIENTE),
        )
        if venta_con_envio_pendiente is not None:
            created_counts["ventas"] += 1

        venta_mostrador_en_camino = _crear_venta_demo(
            db,
            cliente=None,
            vendedor=vendedor,
            items=[
                (ipa, 2, Decimal("3200.00")),
            ],
            envio_data=("Av. Mitre 1234, Posadas", EstadoEnvio.EN_CAMINO),
        )
        if venta_mostrador_en_camino is not None:
            created_counts["ventas"] += 1

        db.commit()

    print("Seed demo completado:", created_counts)


if __name__ == "__main__":
    main()