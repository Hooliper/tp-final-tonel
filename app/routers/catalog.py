from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query 
from sqlalchemy.orm import Session

# Importación de sesión de Base de Datos 
from app.db.session import get_db

# Importación de Modelos ORM 
from app.models.categoria import Categoria 
from app.models.proveedor import Proveedor 
from app.models.producto import Producto

# Importación de Esquemas de Validación 
from app.schemas.catalog import ( 
    CategoriaCrear, CategoriaActualizar, CategoriaRespuesta, 
    ProveedorCrear, ProveedorActualizar, ProveedorRespuesta, 
    ProductoCrear, ProductoActualizar, ProductoRespuesta 
) 

router = APIRouter(tags=["Catálogo"])

###############
# 1. ENDPOINTS DE CATEGORÍAS (/categorias) 
###############

@router.get("/categorias", response_model=List[CategoriaRespuesta]) 
def listar_categorias(db: Session = Depends(get_db)):
    return db.query(Categoria).all()


@router.get("/categorias/{categoria_id}", response_model=CategoriaRespuesta) 
def obtener_categoria(categoria_id: int, db: Session = Depends(get_db)):
    cat = db.query(Categoria).filter(Categoria.id == categoria_id).first()
    if not cat:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    return cat


@router.post("/categorias", response_model=CategoriaRespuesta, status_code=status.HTTP_201_CREATED) 
def crear_categoria(categoria_in: CategoriaCrear, db: Session = Depends(get_db)):
    existe = db.query(Categoria).filter(Categoria.nombre == categoria_in.nombre).first()
    if existe:
        raise HTTPException(status_code=400, detail="Ya existe una categoría con ese nombre")
    
    nueva_cat = Categoria(**categoria_in.model_dump())
    db.add(nueva_cat)
    db.commit()
    db.refresh(nueva_cat)
    return nueva_cat


@router.patch("/categorias/{categoria_id}", response_model=CategoriaRespuesta) 
def actualizar_categoria(categoria_id: int, categoria_in: CategoriaActualizar, db: Session = Depends(get_db)):
    cat = db.query(Categoria).filter(Categoria.id == categoria_id).first()
    if not cat:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    
    datos = categoria_in.model_dump(exclude_unset=True)
    for campo, valor in datos.items():
        setattr(cat, campo, valor)
    
    db.commit()
    db.refresh(cat)
    return cat


@router.delete("/categorias/{categoria_id}", status_code=status.HTTP_204_NO_CONTENT) 
def eliminar_categoria(categoria_id: int, db: Session = Depends(get_db)):
    cat = db.query(Categoria).filter(Categoria.id == categoria_id).first()
    if not cat:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    
    # Regla docs/api.md: Devuelve 409 si la categoría contiene productos
    tiene_productos = db.query(Producto).filter(Producto.categoria_id == categoria_id).first()
    if tiene_productos:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se puede eliminar la categoría porque tiene productos asociados"
        )
    
    db.delete(cat)
    db.commit()
    return None

############
#2. ENDPOINTS DE PROVEEDORES (/proveedores) 
############

@router.get("/proveedores", response_model=List[ProveedorRespuesta]) 
def listar_proveedores(db: Session = Depends(get_db)): 
    return db.query(Proveedor).all()


@router.get("/proveedores/{proveedor_id}", response_model=ProveedorRespuesta) 
def obtener_proveedor(proveedor_id: int, db: Session = Depends(get_db)):
    prov = db.query(Proveedor).filter(Proveedor.id == proveedor_id).first()
    if not prov:
        raise HTTPException(status_code=404, detail="Proveedor no encontrado")
    return prov


@router.post("/proveedores", response_model=ProveedorRespuesta, status_code=status.HTTP_201_CREATED) 
def crear_proveedor(proveedor_in: ProveedorCrear, db: Session = Depends(get_db)):
    existe = db.query(Proveedor).filter(Proveedor.cuit == proveedor_in.cuit).first()
    if existe:
        raise HTTPException(status_code=400, detail="Ya existe un proveedor con ese CUIT")

    nuevo_prov = Proveedor(**proveedor_in.model_dump())
    db.add(nuevo_prov)
    db.commit()
    db.refresh(nuevo_prov)
    return nuevo_prov


@router.patch("/proveedores/{proveedor_id}", response_model=ProveedorRespuesta) 
def actualizar_proveedor(proveedor_id: int, proveedor_in: ProveedorActualizar, db: Session = Depends(get_db)):
    prov = db.query(Proveedor).filter(Proveedor.id == proveedor_id).first()
    if not prov:
        raise HTTPException(status_code=404, detail="Proveedor no encontrado")

    datos = proveedor_in.model_dump(exclude_unset=True)
    for campo, valor in datos.items():
        setattr(prov, campo, valor)

    db.commit()
    db.refresh(prov)
    return prov

#############
# 3. ENDPOINTS DE PRODUCTOS (/productos)
#############


@router.get("/productos", response_model=List[ProductoRespuesta]) 
def listar_productos( 
    categoria_id: Optional[int] = Query(None, description="Filtrar por ID de categoría"), 
    q: Optional[str] = Query(None, description="Buscar por nombre o marca"), 
    activo: Optional[bool] = Query(None, description="Filtrar por estado activo/inactivo"), 
    db: Session = Depends(get_db) 
): 
    query = db.query(Producto) 

    if categoria_id is not None: 
        query = query.filter(Producto.categoria_id == categoria_id) 
    if q: 
        query = query.filter((Producto.nombre.ilike(f"%{q}%")) | (Producto.marca.ilike(f"%{q}%"))) 
        
    if activo is not None: 
        query = query.filter(Producto.activo == activo) 
        
    return query.all()


# NOTA: Declarar /productos/stock-bajo ANTES de /productos/{producto\_id} según docs/api.md 
@router.get("/productos/stock-bajo", response_model=List[ProductoRespuesta]) 
def listar_productos_stock_bajo(db: Session = Depends(get_db)): 
    return db.query(Producto).filter( 
        Producto.stock_actual <= Producto.stock_minimo,
        Producto.activo 
    ).all()


@router.get("/productos/{producto_id}", response_model=ProductoRespuesta) 
def obtener_producto(producto_id: int, db: Session = Depends(get_db)): 
    prod = db.query(Producto).filter(Producto.id == producto_id).first() 
    if not prod: 
        raise HTTPException(status_code=404, detail="Producto no encontrado") 
    return prod


@router.post("/productos", response_model=ProductoRespuesta, status_code=status.HTTP_201_CREATED) 
def crear_producto(producto_in: ProductoCrear, db: Session = Depends(get_db)): 
    cat = db.query(Categoria).filter(Categoria.id == producto_in.categoria_id).first() 
    if not cat: 
        raise HTTPException(status_code=400, detail="La categoría especificada no existe")

    nuevo_prod = Producto(**producto_in.model_dump())
    db.add(nuevo_prod)
    db.commit()
    db.refresh(nuevo_prod)
    return nuevo_prod


@router.patch("/productos/{producto_id}", response_model=ProductoRespuesta) 
def actualizar_producto(producto_id: int, producto_in: ProductoActualizar, db: Session = Depends(get_db)): 
    prod = db.query(Producto).filter(Producto.id == producto_id).first() 
    if not prod: 
        raise HTTPException(status_code=404, detail="Producto no encontrado") 
    
    datos = producto_in.model_dump(exclude_unset=True)
    # NOTA: docs/api.md: No se permite editar stock_actual directamente 
    
    datos.pop("stock_actual", None)

    if "categoria_id" in datos and datos["categoria_id"] is not None: 
        cat = db.query(Categoria).filter(Categoria.id == datos["categoria_id"]).first() 
        if not cat: 
            raise HTTPException(status_code=400, detail="La categoría especificada no existe") 
    
    for campo, valor in datos.items(): 
        setattr(prod, campo, valor) 
    
    db.commit() 
    db.refresh(prod) 
    return prod