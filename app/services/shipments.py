from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.enums import EstadoEnvio, RolUsuario
from app.models.envio import Envio
from app.models.usuario import Usuario
from app.models.venta import Venta
from app.schemas.envio import EnvioCreate, EnvioUpdate

TRANSICIONES_VALIDAS: dict[EstadoEnvio, set[EstadoEnvio]] = {
    EstadoEnvio.PENDIENTE: {EstadoEnvio.EN_CAMINO, EstadoEnvio.CANCELADO},
    EstadoEnvio.EN_CAMINO: {EstadoEnvio.ENTREGADO, EstadoEnvio.CANCELADO},
    EstadoEnvio.ENTREGADO: set(),
    EstadoEnvio.CANCELADO: set(),
}


def _obtener_venta_o_404(db: Session, venta_id: int) -> Venta:
    venta = db.get(Venta, venta_id)
    if venta is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Venta no encontrada",
        )
    return venta


def _obtener_envio_y_venta_o_404(db: Session, venta_id: int) -> tuple[Envio, Venta]:
    envio = db.get(Envio, venta_id)
    if envio is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Envío no encontrado",
        )
    venta = _obtener_venta_o_404(db, venta_id)
    return envio, venta


def crear_envio(
    db: Session,
    venta_id: int,
    datos: EnvioCreate,
    usuario: Usuario,
) -> Envio:
    venta = _obtener_venta_o_404(db, venta_id)

    if usuario.rol == RolUsuario.VENTAS and venta.vendedor_id != usuario.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tenés permiso para crear el envío de esta venta",
        )

    if venta.envio is not None or db.get(Envio, venta_id) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="La venta ya tiene un envío registrado",
        )

    envio = Envio(
        venta_id=venta_id,
        direccion=datos.direccion,
        estado=EstadoEnvio.PENDIENTE,
    )
    db.add(envio)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="La venta ya tiene un envío registrado",
        ) from exc

    db.refresh(envio)
    return envio


def listar_envios(db: Session, usuario: Usuario) -> list[Envio]:
    if usuario.rol in (RolUsuario.ADMINISTRADOR, RolUsuario.DEPOSITO):
        stmt = select(Envio).order_by(Envio.venta_id.desc())
        return list(db.scalars(stmt).all())

    if usuario.rol == RolUsuario.VENTAS:
        stmt = (
            select(Envio)
            .join(Venta, Envio.venta_id == Venta.id)
            .where(Venta.vendedor_id == usuario.id)
            .order_by(Envio.venta_id.desc())
        )
        return list(db.scalars(stmt).all())

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="No tenés permiso para listar los envíos",
    )


def obtener_envio(db: Session, venta_id: int, usuario: Usuario) -> Envio:
    envio, venta = _obtener_envio_y_venta_o_404(db, venta_id)

    if usuario.rol == RolUsuario.VENTAS and venta.vendedor_id != usuario.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tenés permiso para ver este envío",
        )

    return envio


def actualizar_envio(
    db: Session,
    venta_id: int,
    datos: EnvioUpdate,
    usuario: Usuario,
) -> Envio:
    if usuario.rol not in (RolUsuario.ADMINISTRADOR, RolUsuario.DEPOSITO):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tenés permiso para actualizar envíos",
        )

    envio = db.get(Envio, venta_id)
    if envio is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Envío no encontrado",
        )

    if datos.direccion is not None:
        if envio.estado != EstadoEnvio.PENDIENTE:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Solo se puede modificar la dirección mientras el envío está pendiente",
            )
        envio.direccion = datos.direccion

    if datos.estado is not None and datos.estado != envio.estado:
        estados_permitidos = TRANSICIONES_VALIDAS[envio.estado]
        if datos.estado not in estados_permitidos:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    f"No se puede cambiar el estado de '{envio.estado.value}' "
                    f"a '{datos.estado.value}'"
                ),
            )
        envio.estado = datos.estado

    db.commit()
    db.refresh(envio)
    return envio