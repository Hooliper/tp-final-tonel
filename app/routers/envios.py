from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.deps import get_db, require_roles
from app.models.enums import RolUsuario
from app.models.usuario import Usuario
from app.schemas.envio import EnvioCreate, EnvioResponse, EnvioUpdate
from app.services.shipments import (
    actualizar_envio,
    crear_envio,
    listar_envios,
    obtener_envio,
)

router = APIRouter(tags=["envios"])


@router.post(
    "/ventas/{venta_id}/envio",
    response_model=EnvioResponse,
    status_code=status.HTTP_201_CREATED,
)
def crear_envio_endpoint(
    venta_id: int,
    datos: EnvioCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(require_roles(RolUsuario.ADMINISTRADOR, RolUsuario.VENTAS)),
) -> EnvioResponse:
    """Crea un envío en estado pendiente para una venta (ventas solo sobre ventas propias)."""
    return crear_envio(db=db, venta_id=venta_id, datos=datos, usuario=usuario)


@router.get("/envios", response_model=list[EnvioResponse])
def listar_envios_endpoint(
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(
        require_roles(RolUsuario.ADMINISTRADOR, RolUsuario.DEPOSITO, RolUsuario.VENTAS)
    ),
) -> list[EnvioResponse]:
    """Lista los envíos (admin y depósito ven todos; ventas solo los de sus ventas)."""
    return listar_envios(db=db, usuario=usuario)


@router.get("/envios/{venta_id}", response_model=EnvioResponse)
def obtener_envio_endpoint(
    venta_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(
        require_roles(RolUsuario.ADMINISTRADOR, RolUsuario.DEPOSITO, RolUsuario.VENTAS)
    ),
) -> EnvioResponse:
    """Obtiene el envío asociado a una venta respetando rol y pertenencia."""
    return obtener_envio(db=db, venta_id=venta_id, usuario=usuario)


@router.patch("/envios/{venta_id}", response_model=EnvioResponse)
def actualizar_envio_endpoint(
    venta_id: int,
    datos: EnvioUpdate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(require_roles(RolUsuario.ADMINISTRADOR, RolUsuario.DEPOSITO)),
) -> EnvioResponse:
    """Actualiza el estado o la dirección (solo en pendiente) para admin y depósito."""
    return actualizar_envio(db=db, venta_id=venta_id, datos=datos, usuario=usuario)