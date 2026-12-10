
from typing import Annotated

from fastapi import APIRouter, Depends, Path, status
from sqlalchemy.orm import Session

from app.core.deps import require_roles
from app.db.session import get_db
from app.models import RolUsuario, Usuario
from app.schemas.venta import VentaEntrada, VentaResumen, VentaSalida
from app.services.venta_service import crear_venta, listar_ventas, obtener_venta

router = APIRouter(prefix="/ventas", tags=["ventas"])


@router.post("", response_model=VentaSalida, status_code=status.HTTP_201_CREATED)
def registrar_venta(
    datos: VentaEntrada,
    usuario: Annotated[
        Usuario, Depends(require_roles(RolUsuario.ADMINISTRADOR, RolUsuario.VENTAS))
    ],
    db: Annotated[Session, Depends(get_db)],
) -> VentaSalida:
    """Registra una venta y descuenta el stock de los productos.

    El cliente es opcional. Si no se indica, se registra como Consumidor Final.
    El precio se obtiene del catálogo y el vendedor del usuario autenticado.

    Si algún producto no tiene stock suficiente, se rechaza toda la venta.
    """
    return crear_venta(db, datos, usuario)


@router.get("", response_model=list[VentaResumen])
def consultar_ventas(
    usuario: Annotated[
        Usuario, Depends(require_roles(RolUsuario.ADMINISTRADOR, RolUsuario.VENTAS))
    ],
    db: Annotated[Session, Depends(get_db)],
) -> list[VentaResumen]:
    """Lista las ventas de la más reciente a la más antigua.

    El administrador puede consultar todas las ventas.
    Los vendedores solamente pueden consultar sus propias ventas.
    """
    return listar_ventas(db, usuario)


@router.get(
    "/{venta_id}",
    response_model=VentaSalida,
    responses={404: {"description": "Venta no encontrada"}},
)
def consultar_venta(
    venta_id: Annotated[int, Path(gt=0, le=2_147_483_647)],
    usuario: Annotated[
        Usuario, Depends(require_roles(RolUsuario.ADMINISTRADOR, RolUsuario.VENTAS))
    ],
    db: Annotated[Session, Depends(get_db)],
) -> VentaSalida:
    """Consulta una venta por ID, incluyendo sus productos y cantidades.

    El administrador puede consultar cualquier venta.
    Los vendedores solamente pueden consultar sus propias ventas.
    """
    return obtener_venta(db, venta_id, usuario)
