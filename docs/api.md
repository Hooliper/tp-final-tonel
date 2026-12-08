# Contrato de API — Tonelclic

> **Contrato de trabajo del equipo.** Swagger (`/docs`) es la verdad técnica de los schemas;
> esta tabla define qué endpoints existen, quién los hace y con qué permisos.
> Si un PR agrega o cambia un endpoint, actualiza esta tabla en el mismo PR.
>
> Última actualización: 2026-12-08

## Leyenda

- **público:** no requiere token.
- **autenticado:** requiere token válido; incluye usuarios pendientes solo para `/me`.
- **admin / ventas / deposito:** requieren usuario activo con ese rol.
- **propias:** además del rol, se valida que el recurso pertenezca al usuario.
- **Estado:** `pendiente`, `en curso` o `hecho`.

## Endpoints

### Autenticación y usuarios — P2

| Método | Ruta | Roles | Estado | Notas |
|---|---|---|---|---|
| POST | `/registro` | público | hecho | body: `nombre`, `email`, `password`; crea `estado=pendiente`, `rol=NULL`; 409 si el email existe; rate limit 3/min por IP |
| POST | `/login` | público | hecho | OAuth2 form: `username=email`, `password`; devuelve `access_token`; pendiente puede entrar; inactivo 403; rate limit 5/min por IP |
| GET | `/me` | autenticado | hecho | incluye nombre, email, rol y estado; permitido para pendientes |
| GET | `/usuarios` | admin | hecho | listado; filtros opcionales `estado` y `rol` |
| GET | `/usuarios/{id}` | admin | hecho | detalle |
| PATCH | `/usuarios/{id}` | admin | hecho | body: `rol`, `estado` (`activo`/`inactivo`); activar exige rol; no auto-degradarse |

### Catálogo — P3

| Método | Ruta | Roles | Estado | Notas |
|---|---|---|---|---|
| GET | `/categorias` | admin, ventas, deposito | pendiente | listado |
| GET | `/categorias/{id}` | admin, ventas, deposito | pendiente | detalle |
| POST | `/categorias` | admin | pendiente | nombre único |
| PATCH | `/categorias/{id}` | admin | pendiente | nombre |
| DELETE | `/categorias/{id}` | admin | pendiente | 409 si tiene productos |
| GET | `/productos` | admin, ventas, deposito | pendiente | filtros: `categoria_id`, `q`, `activo` |
| GET | `/productos/stock-bajo` | admin, ventas, deposito | pendiente | `stock_actual <= stock_minimo` y `activo=true`; declarar antes de `/productos/{id}` |
| GET | `/productos/{id}` | admin, ventas, deposito | pendiente | detalle |
| POST | `/productos` | admin | pendiente | nombre, precio, stock mínimo, categoría, activo |
| PATCH | `/productos/{id}` | admin | pendiente | **no permite editar `stock_actual`**; baja lógica con `activo=false` |
| GET | `/proveedores` | admin, deposito | pendiente | depósito necesita leer para registrar compras |
| GET | `/proveedores/{id}` | admin, deposito | pendiente | detalle |
| POST | `/proveedores` | admin | pendiente | razón social y contacto obligatorios |
| PATCH | `/proveedores/{id}` | admin | pendiente | baja lógica con `activo=false` |

### Compras y stock — P4

| Método | Ruta | Roles | Estado | Notas |
|---|---|---|---|---|
| POST | `/compras` | admin, deposito | pendiente | body: `proveedor_id` + `items`; suma stock; crea movimientos; transacción |
| GET | `/compras` | admin, deposito | pendiente | depósito ve todas las compras del depósito |
| GET | `/compras/{id}` | admin, deposito | pendiente | detalle con líneas |
| POST | `/ajustes` | admin, deposito | pendiente | body: `producto_id`, `cantidad` con signo, `motivo`; crea movimiento `ajuste` |
| GET | `/movimientos` | admin, deposito | pendiente | filtros: `producto_id`, `tipo`, `desde`, `hasta` |

### Ventas — P5

| Método | Ruta | Roles | Estado | Notas |
|---|---|---|---|---|
| POST | `/ventas` | admin, ventas | pendiente | body: `cliente_id` opcional + `items`; atómica; `vendedor_id` del token; rechaza toda la venta si falta stock |
| GET | `/ventas` | admin; ventas propias | pendiente | admin ve todas; ventas solo las suyas |
| GET | `/ventas/{id}` | admin; ventas propias | pendiente | ownership; incluye `cliente_nombre` |

### Clientes y envíos — P6

| Método | Ruta | Roles | Estado | Notas |
|---|---|---|---|---|
| GET | `/clientes` | admin, ventas | pendiente | maestro compartido |
| GET | `/clientes/{id}` | admin, ventas | pendiente | detalle |
| POST | `/clientes` | admin, ventas | pendiente | nombre obligatorio |
| PATCH | `/clientes/{id}` | admin, ventas | pendiente | baja lógica con `activo=false` |
| POST | `/ventas/{venta_id}/envio` | admin; ventas propias | pendiente | body: `direccion`; 1:1; estado inicial `pendiente`; 409 si ya existe |
| GET | `/envios` | admin; deposito; ventas propias | pendiente | admin/depósito ven todos; ventas solo los de sus ventas |
| GET | `/envios/{venta_id}` | admin; deposito; ventas propias | pendiente | detalle |
| PATCH | `/envios/{venta_id}` | admin, deposito | pendiente | body: `estado` y/o `direccion`; dirección solo si está `pendiente`; validar transiciones; ventas no actualiza |

### Infraestructura — P1

| Método | Ruta | Roles | Estado | Notas |
|---|---|---|---|---|
| GET | `/health` | público | hecho | estado de la API |
| GET | `/health/db` | público | hecho | `SELECT 1` contra PostgreSQL |

## Respuestas de ejemplo

### Venta con “Consumidor Final”

```json
{
  "id": 12,
  "fecha": "2026-12-05T14:30:00Z",
  "cliente_id": null,
  "cliente_nombre": "Consumidor Final",
  "vendedor_id": 2,
  "total": "12500.00",
  "detalles": [
    {
      "producto_id": 1,
      "cantidad": 2,
      "precio_unitario": "6250.00"
    }
  ]
}
```

`cliente_nombre` es calculado: si `cliente_id` es `NULL`, vale `"Consumidor Final"`.

### Error

```json
{
  "detail": "Stock insuficiente para el producto 1"
}
```

## Convenciones rápidas

- Dinero: string decimal con dos decimales (`"12500.00"`).
- Fechas: ISO 8601 UTC (`2026-12-05T14:30:00Z`).
- IDs: enteros.
- Errores: `{"detail": "..."}`.
- `401`: token ausente/inválido o credenciales incorrectas.
- `403` o `404`: rol insuficiente, usuario pendiente/inactivo o recurso ajeno.
- `409`: stock insuficiente, email duplicado o envío ya existente.
- `422`: validación de Pydantic.
- `429`: rate limit.
- Nunca devolver `password_hash`.

## Reglas de actualización

1. Cada PR actualiza las filas de su módulo.
2. No se crean rutas fuera del prefijo asignado.
3. Si un endpoint cambia de contrato, se avisa en el PR y se actualiza `docs/decisiones.md` si cambia una regla de negocio.
4. Las rutas estáticas van antes que las dinámicas (`/productos/stock-bajo` antes de `/productos/{id}`).
