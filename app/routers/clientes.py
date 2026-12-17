from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.deps import require_roles
from app.db.session import get_db
from app.models import RolUsuario, Usuario
from app.models.cliente import Cliente
from app.schemas.cliente import ClienteCreate, ClienteResponse, ClienteUpdate

router = APIRouter(prefix="/clientes", tags=["clientes"])

ClienteUser = Annotated[Usuario, Depends(require_roles(RolUsuario.ADMINISTRADOR, RolUsuario.VENTAS))]


@router.get("", response_model=list[ClienteResponse])
def listar_clientes(
    _usuario: ClienteUser,
    db: Annotated[Session, Depends(get_db)],
):
    """Lista los clientes (maestro compartido para admin y ventas)."""
    stmt = select(Cliente).order_by(Cliente.id)
    return list(db.scalars(stmt).all())


@router.get("/{cliente_id}", response_model=ClienteResponse)
def obtener_cliente(
    cliente_id: int,
    _usuario: ClienteUser,
    db: Annotated[Session, Depends(get_db)],
):
    """Obtiene el detalle de un cliente por ID."""
    cliente = db.get(Cliente, cliente_id)
    if cliente is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cliente no encontrado",
        )
    return cliente


@router.post("", response_model=ClienteResponse, status_code=status.HTTP_201_CREATED)
def crear_cliente(
    datos: ClienteCreate,
    _usuario: ClienteUser,
    db: Annotated[Session, Depends(get_db)],
):
    """Crea un cliente nuevo (`nombre` obligatorio)."""
    cliente = Cliente(
        nombre=datos.nombre,
        documento=datos.documento,
        telefono=datos.telefono,
        direccion=datos.direccion,
    )
    db.add(cliente)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un cliente con ese documento",
        ) from exc
    db.refresh(cliente)
    return cliente


@router.patch("/{cliente_id}", response_model=ClienteResponse)
def actualizar_cliente(
    cliente_id: int,
    datos: ClienteUpdate,
    _usuario: ClienteUser,
    db: Annotated[Session, Depends(get_db)],
):
    """Actualiza datos de un cliente o realiza baja lógica con `activo=false`."""
    cliente = db.get(Cliente, cliente_id)
    if cliente is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cliente no encontrado",
        )

    cambios = datos.model_dump(exclude_unset=True)
    if not cambios:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No hay datos para actualizar",
        )

    for campo, valor in cambios.items():
        setattr(cliente, campo, valor)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un cliente con ese documento",
        ) from exc

    db.refresh(cliente)
    return cliente