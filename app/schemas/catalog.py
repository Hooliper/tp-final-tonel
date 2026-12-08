from typing import Optional 
from pydantic import BaseModel, ConfigDict, EmailStr, Field

# ========================================== 
# 1\. ESQUEMAS DE CATEGORÍA 
# ========================================== 
class CategoriaBase(BaseModel): 
    nombre: str = Field(..., min_length=2, max_length=50, description="Nombre único de la categoría") 
    descripcion: Optional[str] = Field(None, max_length=255)

class CategoriaCrear(CategoriaBase): 
    pass

class CategoriaActualizar(BaseModel): 
    nombre: Optional[str] = Field(None, min_length=2, max_length=50) 
    descripcion: Optional[str] = Field(None, max_length=255)

class CategoriaRespuesta(CategoriaBase): 
    id: int 
    model_config = ConfigDict(from_attributes=True)


# ========================================== 
# 2. ESQUEMAS DE PROVEEDOR 
# ========================================== 
class ProveedorBase(BaseModel): 
    nombre: str = Field(..., min_length=2, max_length=100) 
    cuit: str = Field(..., min_length=11, max_length=13, description="CUIT del proveedor") 
    telefono: Optional[str] = Field(None, max_length=30) 
    email: Optional[EmailStr] = None 
    direccion: Optional[str] = Field(None, max_length=200)

class ProveedorCrear(ProveedorBase): 
    pass

class ProveedorActualizar(BaseModel): 
    nombre: Optional[str] = Field(None, min_length=2, max_length=100) 
    cuit: Optional[str] = Field(None, min_length=11, max_length=13) 
    telefono: Optional[str] = None 
    email: Optional[EmailStr] = None 
    direccion: Optional[str] = None

class ProveedorRespuesta(ProveedorBase): 
    id: int 
    model_config = ConfigDict(from_attributes=True)


# ========================================== 
# 3. ESQUEMAS DE PRODUCTO 
# ========================================== 
class ProductoBase(BaseModel): 
    nombre: str = Field(..., min_length=2, max_length=100) 
    marca: str = Field(..., min_length=2, max_length=50) 
    categoria_id: int = Field(..., description="ID de la categoría asignada") 
    presentacion: str = Field(..., description="Ej: 750ml, 1L, Pack x6") 
    precio: float = Field(..., gt=0, description="Precio de venta mayor a 0") 
    stock_minimo: int = Field(0, ge=0, description="Umbral para alerta de stock bajo") 
    activo: bool = True

class ProductoCrear(ProductoBase): 
    # Nota: No se incluye stock_actual al crear. 
    # El stock inicial se ingresa mediante compras o movimientos de stock. 
    pass

class ProductoActualizar(BaseModel): 
    nombre: Optional[str] = Field(None, min_length=2, max_length=100) 
    marca: Optional[str] = Field(None, min_length=2, max_length=50) 
    categoria_id: Optional[int] = None 
    presentacion: Optional[str] = None 
    precio: Optional[float] = Field(None, gt=0) 
    stock_minimo: Optional[int] = Field(None, ge=0) 
    activo: Optional[bool] = None

class ProductoRespuesta(ProductoBase): 
    id: int 
    stock_actual: int = Field(..., ge=0, description="Valor de lectura mantenido por movimientos") 
    model_config = ConfigDict(from_attributes=True)












