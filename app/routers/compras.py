from typing import Annotated

from fastapi import APIRouter, Depends, Path, status
from sqlalchemy.orm import Session

from app.core.deps import require_roles
from app.db.session import get_db
from app.models import Compra, RolUsuario, Usuario
from app.schemas.compra import CompraEntrada, CompraResumen, CompraSalida
from app.services.compra_service import crear_compra, listar_compras, obtener_compra

router = APIRouter(prefix="/compras", tags=["compras"])

DbSession = Annotated[Session, Depends(get_db)]
UsuarioCompras = Annotated[
    Usuario, Depends(require_roles(RolUsuario.ADMINISTRADOR, RolUsuario.DEPOSITO))
]


@router.post("", response_model=CompraSalida, status_code=status.HTTP_201_CREATED)
def registrar_compra(datos: CompraEntrada, usuario: UsuarioCompras, db: DbSession) -> Compra:
    """Registra una compra a un proveedor activo.

    Recibe el ID del proveedor y uno o más ítems con el ID del producto activo,
    la cantidad y el costo unitario. Calcula el total, suma las cantidades al
    stock y registra un movimiento de entrada por producto en una sola transacción.

    Requiere un usuario activo con rol de administrador o depósito. La compra
    queda asociada al usuario autenticado y devuelve **201 Created** con su detalle.
    """
    return crear_compra(db, datos, usuario.id)


@router.get("", response_model=list[CompraResumen])
def consultar_compras(_usuario: UsuarioCompras, db: DbSession) -> list[Compra]:
    """Lista las compras registradas, de la más reciente a la más antigua.

    Disponible para usuarios activos con rol de administrador o depósito.
    Devuelve el ID, proveedor, usuario que registró la compra, fecha y total.
    """
    return listar_compras(db)


@router.get(
    "/{compra_id}",
    response_model=CompraSalida,
    responses={404: {"description": "Compra no encontrada"}},
)
def consultar_compra(
    compra_id: Annotated[int, Path(gt=0, le=2_147_483_647)],
    _usuario: UsuarioCompras,
    db: DbSession,
) -> Compra:
    """Consulta una compra por ID con los productos, cantidades y costos unitarios.

    Disponible para usuarios activos con rol de administrador o depósito.
    """
    return obtener_compra(db, compra_id)
