from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.deps import ActiveUser, get_db, require_roles
from app.models import Categoria, Producto, Proveedor, RolUsuario
from app.schemas.catalog import (
    CategoriaCreate,
    CategoriaResponse,
    CategoriaUpdate,
    ProductoCreate,
    ProductoResponse,
    ProductoUpdate,
    ProveedorCreate,
    ProveedorResponse,
    ProveedorUpdate,
)

router = APIRouter(tags=["Catálogo"])

CATEGORIA_DUPLICADA = "Ya existe una categoría con ese nombre"


def _verificar_nombre_categoria_libre(
    db: Session, nombre: str, excluir_id: int | None = None
) -> None:
    query = select(Categoria.id).where(Categoria.nombre == nombre)
    if excluir_id is not None:
        query = query.where(Categoria.id != excluir_id)
    if db.scalars(query).first() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=CATEGORIA_DUPLICADA,
        )


def _commit_categoria(db: Session) -> None:
    """Commit que traduce la violación de nombre único (carrera) a 409."""
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=CATEGORIA_DUPLICADA,
        ) from exc


# ==========================================
# ENDPOINTS: CATEGORÍAS
# ==========================================


@router.get("/categorias", response_model=list[CategoriaResponse])
def listar_categorias(
    current_user: ActiveUser,
    db: Session = Depends(get_db),
):
    result = db.scalars(select(Categoria)).all()
    return result


@router.post(
    "/categorias",
    response_model=CategoriaResponse,
    status_code=status.HTTP_201_CREATED,
)
def crear_categoria(
    categoria_in: CategoriaCreate,
    current_user: Annotated[dict, Depends(require_roles(RolUsuario.ADMINISTRADOR))],
    db: Session = Depends(get_db),
):
    _verificar_nombre_categoria_libre(db, categoria_in.nombre)

    categoria = Categoria(**categoria_in.model_dump())
    db.add(categoria)
    _commit_categoria(db)
    db.refresh(categoria)
    return categoria


@router.get("/categorias/{categoria_id}", response_model=CategoriaResponse)
def obtener_categoria(
    categoria_id: int,
    current_user: ActiveUser,
    db: Session = Depends(get_db),
):
    categoria = db.get(Categoria, categoria_id)
    if not categoria:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Categoría no encontrada",
        )
    return categoria


@router.patch("/categorias/{categoria_id}", response_model=CategoriaResponse)
def actualizar_categoria(
    categoria_id: int,
    categoria_in: CategoriaUpdate,
    current_user: Annotated[dict, Depends(require_roles(RolUsuario.ADMINISTRADOR))],
    db: Session = Depends(get_db),
):
    categoria = db.get(Categoria, categoria_id)
    if not categoria:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Categoría no encontrada",
        )

    update_data = categoria_in.model_dump(exclude_unset=True)
    if "nombre" in update_data:
        _verificar_nombre_categoria_libre(db, update_data["nombre"], excluir_id=categoria_id)

    for field, value in update_data.items():
        setattr(categoria, field, value)

    _commit_categoria(db)
    db.refresh(categoria)
    return categoria


@router.delete("/categorias/{categoria_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_categoria(
    categoria_id: int,
    current_user: Annotated[dict, Depends(require_roles(RolUsuario.ADMINISTRADOR))],
    db: Session = Depends(get_db),
):
    categoria = db.get(Categoria, categoria_id)
    if not categoria:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Categoría no encontrada",
        )

    productos_asociados = db.scalars(
        select(Producto).where(Producto.categoria_id == categoria_id)
    ).first()

    if productos_asociados:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se puede eliminar la categoría porque tiene productos asociados",
        )

    db.delete(categoria)
    db.commit()
    return None


# ==========================================
# ENDPOINTS: PROVEEDORES
# ==========================================


@router.get("/proveedores", response_model=list[ProveedorResponse])
def listar_proveedores(
    current_user: Annotated[
        dict, Depends(require_roles(RolUsuario.ADMINISTRADOR, RolUsuario.DEPOSITO))
    ],
    db: Session = Depends(get_db),
):
    result = db.scalars(select(Proveedor)).all()
    return result


@router.post(
    "/proveedores",
    response_model=ProveedorResponse,
    status_code=status.HTTP_201_CREATED,
)
def crear_proveedor(
    proveedor_in: ProveedorCreate,
    current_user: Annotated[dict, Depends(require_roles(RolUsuario.ADMINISTRADOR))],
    db: Session = Depends(get_db),
):
    proveedor = Proveedor(**proveedor_in.model_dump())
    db.add(proveedor)
    db.commit()
    db.refresh(proveedor)
    return proveedor


@router.get("/proveedores/{proveedor_id}", response_model=ProveedorResponse)
def obtener_proveedor(
    proveedor_id: int,
    current_user: Annotated[
        dict, Depends(require_roles(RolUsuario.ADMINISTRADOR, RolUsuario.DEPOSITO))
    ],
    db: Session = Depends(get_db),
):
    proveedor = db.get(Proveedor, proveedor_id)
    if not proveedor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Proveedor no encontrado",
        )
    return proveedor


@router.patch("/proveedores/{proveedor_id}", response_model=ProveedorResponse)
def actualizar_proveedor(
    proveedor_id: int,
    proveedor_in: ProveedorUpdate,
    current_user: Annotated[dict, Depends(require_roles(RolUsuario.ADMINISTRADOR))],
    db: Session = Depends(get_db),
):
    proveedor = db.get(Proveedor, proveedor_id)
    if not proveedor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Proveedor no encontrado",
        )

    update_data = proveedor_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(proveedor, field, value)

    db.commit()
    db.refresh(proveedor)
    return proveedor


# ==========================================
# ENDPOINTS: PRODUCTOS
# ==========================================


@router.get("/productos/stock-bajo", response_model=list[ProductoResponse])
def listar_productos_stock_bajo(
    current_user: ActiveUser,
    db: Session = Depends(get_db),
):
    query = select(Producto).where(
        Producto.stock_actual <= Producto.stock_minimo,
        Producto.activo.is_(True),
    )
    result = db.scalars(query).all()
    return result


@router.get("/productos", response_model=list[ProductoResponse])
def listar_productos(
    current_user: ActiveUser,
    q: str | None = Query(None, description="Buscar por nombre de producto", pattern=r"^[^\x00]*$"),
    categoria_id: int | None = Query(None, description="Filtrar por categoría"),
    activo: bool | None = Query(None, description="Filtrar por estado activo"),
    db: Session = Depends(get_db),
):
    query = select(Producto)

    if q:
        query = query.where(Producto.nombre.icontains(q))
    if categoria_id is not None:
        query = query.where(Producto.categoria_id == categoria_id)
    if activo is not None:
        query = query.where(Producto.activo == activo)

    result = db.scalars(query).all()
    return result


@router.post(
    "/productos",
    response_model=ProductoResponse,
    status_code=status.HTTP_201_CREATED,
)
def crear_producto(
    producto_in: ProductoCreate,
    current_user: Annotated[dict, Depends(require_roles(RolUsuario.ADMINISTRADOR))],
    db: Session = Depends(get_db),
):
    categoria = db.get(Categoria, producto_in.categoria_id)
    if not categoria:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La categoría especificada no existe",
        )

    producto = Producto(**producto_in.model_dump())
    db.add(producto)
    db.commit()
    db.refresh(producto)
    return producto


@router.get("/productos/{producto_id}", response_model=ProductoResponse)
def obtener_producto(
    producto_id: int,
    current_user: ActiveUser,
    db: Session = Depends(get_db),
):
    producto = db.get(Producto, producto_id)
    if not producto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado",
        )
    return producto


@router.patch("/productos/{producto_id}", response_model=ProductoResponse)
def actualizar_producto(
    producto_id: int,
    producto_in: ProductoUpdate,
    current_user: Annotated[dict, Depends(require_roles(RolUsuario.ADMINISTRADOR))],
    db: Session = Depends(get_db),
):
    producto = db.get(Producto, producto_id)
    if not producto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado",
        )

    update_data = producto_in.model_dump(exclude_unset=True)

    if "categoria_id" in update_data:
        categoria = db.get(Categoria, update_data["categoria_id"])
        if not categoria:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="La categoría especificada no existe",
            )

    for field, value in update_data.items():
        setattr(producto, field, value)

    db.commit()
    db.refresh(producto)
    return producto
