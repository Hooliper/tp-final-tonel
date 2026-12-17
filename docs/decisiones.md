# Decisiones y reglas de negocio — Tonelclic

> **Fuente de verdad del proyecto.** Si una regla cambia, se actualiza este archivo en el mismo PR.
> El chat sirve para coordinar, pero no reemplaza este documento.
>
> Grupo: Sodastereo · Última actualización: 2026-12-09

## 1. Alcance

**Núcleo:**
- Catálogo de categorías, productos y proveedores.
- Compras a proveedores con entrada de stock.
- Ventas con múltiples productos y descuento de stock.
- Ajustes manuales de inventario.
- Clientes.
- Envíos con estados.
- Consulta de stock bajo.

**Fuera de alcance:**
- Facturación electrónica.
- Medios de pago.
- Tienda online para clientes finales.
- Seguimiento con mapas.
- Múltiples sucursales.
- Reportes avanzados.
- Cancelación de ventas o compras.

## 2. Roles y permisos

| Módulo | Administrador | Ventas | Depósito |
|---|---|---|---|
| Usuarios y roles | Activar, desactivar, asignar rol | — | — |
| Categorías | CRUD | Lectura | Lectura |
| Productos | CRUD | Lectura | Lectura |
| Proveedores | CRUD | — | Lectura |
| Compras | Crear / ver todas | — | Crear / ver todas |
| Ajustes de stock | Sí | — | Sí |
| Movimientos | Ver todos | — | Ver todos |
| Ventas | Crear / ver todas | Crear / ver propias | — |
| Clientes | CRUD | CRUD | — |
| Envíos | Crear / ver / cambiar estado | Crear / ver propios | Ver / cambiar estado |
| Stock bajo | Ver | Ver | Ver |

## 3. Autenticación y usuarios

- `POST /registro` es público y crea usuarios con `estado = pendiente` y `rol = NULL`.
- `POST /login` es público y usa el formato OAuth2 (`username = email`, `password`).
- Un usuario **pendiente puede iniciar sesión** y ver `/me`, pero no puede operar.
- Las rutas de negocio exigen `estado = activo` **y** un rol asignado.
- Un usuario **inactivo no puede iniciar sesión**.
- El JWT lleva `sub = usuario.id`. El rol y el estado se leen de la base en cada request, no se confía solo en el token.
- Rate limiting obligatorio en `/login` (5 por minuto) y `/registro` (3 por minuto), por IP. Al superarlo responde `429` con `{"detail": "..."}`.
- Contraseñas con bcrypt. Mínimo 8 caracteres y máximo 72 bytes (límite de bcrypt).
- Login con email inexistente o contraseña incorrecta devuelve el mismo `401`, para no revelar qué emails están registrados.
- Un usuario inactivo recibe `403` en `/login` y en cualquier ruta, aunque tenga un token emitido antes.
- Un usuario pendiente recibe `403` en cualquier ruta que no sea `/me`.
- `PATCH /usuarios/{id}` solo acepta `estado` `activo` o `inactivo`; no se vuelve a `pendiente`.
- El email se guarda en minúsculas y es único.
- `nombre` es obligatorio.
- El administrador no puede desactivarse a sí mismo ni quitarse su propio rol de administrador.
- Para activar un usuario se le debe asignar un rol.
- Las respuestas nunca incluyen `password_hash`.

## 4. Ownership

- **Ventas:** solo accede a sus propias ventas y a los envíos de esas ventas. `vendedor_id` sale del token, nunca del body.
- **Depósito:** ve todas las compras y todos los movimientos del depósito; puede actualizar el estado de cualquier envío. `usuario_id` sale del token al crear.
- **Administrador:** accede a todo.
- **Clientes y catálogo:** son maestros compartidos, no recursos personales.
- Toda ruta que reciba un ID debe verificar rol **y** pertenencia cuando corresponda. Si no, devuelve `403` o `404` según el caso.

## 5. Stock

- `Producto.stock_actual` es el stock vigente.
- `MovimientoStock` es el historial auditable; no se edita ni se borra.
- `MovimientoStock.cantidad` es **con signo**:
  - `+` en entradas.
  - `-` en salidas.
  - `+` o `-` en ajustes.
- `tipo` solo puede ser `entrada`, `salida` o `ajuste`.
- Cada compra, venta o ajuste genera un movimiento **por producto**.
- La cantidad no puede ser 0.
- `stock_actual` **no se edita desde el CRUD de productos**. Solo cambia por compras, ventas o ajustes.
- Compras, ventas y ajustes se ejecutan en una sola transacción.
- Antes de vender o comprar se bloquean las filas de producto con `SELECT ... FOR UPDATE`, ordenadas por `producto_id` para evitar deadlocks.
- Nunca se permite stock negativo. Si falta stock, se rechaza la operación completa con `409`.
- No se guarda `stock_resultante`; el stock vigente está en `Producto`.
- En ajustes manuales, `motivo` es obligatorio.
- En ventas y compras, el `motivo` se genera automáticamente (`"Venta #12"`, `"Compra #3"`).
- Para registrar una venta, llamar primero a `bloquear_productos(db, ids)`.
  Luego, por cada producto, llamar a `registrar_movimiento` con
  `tipo=TipoMovimiento.SALIDA`, cantidad negativa y `venta_id`.
  Si falta stock, el `409` debe propagarse y la transacción de venta debe
  revertirse completa.
- Se permite ajustar el stock de productos activos e inactivos, por ejemplo para registrar una rotura de un producto discontinuado. El motivo sigue siendo obligatorio y el stock resultante debe ser mayor o igual a cero.

## 6. Ventas

- Venta multi-ítem y atómica: si falta stock de un ítem, se rechaza la venta completa.
- No se permiten ventas vacías.
- Las líneas duplicadas del mismo producto se consolidan antes de validar.
- Solo se pueden vender productos con `activo = true`.
- Se guarda `precio_unitario` en `DetalleVenta`: el precio histórico no cambia si luego cambia `Producto.precio`.
- `cliente_id` es opcional. Si viene, el cliente debe existir y estar activo.
- Si no hay cliente, la respuesta muestra `cliente_nombre = "Consumidor Final"`.
- `cliente_nombre` es calculado, no se guarda en la tabla `Venta`.
- `vendedor_id` sale del token.
- El total se calcula sumando `cantidad * precio_unitario` de los detalles.
- No hay `metodo_pago`.
- No hay estado de venta ni cancelación.

## 7. Compras

- Compra multi-ítem y atómica.
- Suma stock y crea un `MovimientoStock` de tipo `entrada` por producto.
- Las líneas duplicadas del mismo producto se consolidan si tienen el mismo costo unitario. Si los costos difieren, la compra se rechaza con `400`.
- Solo se compran productos activos.
- El proveedor debe existir y estar activo.
- `usuario_id` sale del token.
- Se guarda `costo_unitario` en `DetalleCompra`.
- La compra **no** modifica `Producto.precio`; solo suma stock y registra el costo.
- El total se calcula sumando `cantidad * costo_unitario`.
- Depósito ve todas las compras del depósito.
- No hay estado de compra ni cancelación.

## 8. Envíos

- Relación 1:1 con venta: `envio.venta_id` es PK.
- Se crea un envío para una venta existente.
- La dirección es obligatoria.
- Estado inicial: `pendiente`.
- Estados permitidos: `pendiente`, `en_camino`, `entregado`, `cancelado`.
- Transiciones:
  - `pendiente → en_camino → entregado`
  - `pendiente` o `en_camino` → `cancelado`
  - `entregado` y `cancelado` son terminales.
- Ventas crea y ve el envío de sus propias ventas.
- Depósito y administrador ven todos y actualizan el estado.
- Administrador puede crear el envío de cualquier venta.
- La dirección se puede corregir mientras el envío esté en `pendiente`. Una vez `en_camino` o en un estado terminal, no se edita.
- No se guardan fechas ni costo de envío.

## 9. Convenciones de API

- Rutas en español y en plural: `/productos`, `/ventas`, `/compras`, `/clientes`, `/envios`.
- Sin prefijo `/api/v1`; las rutas cuelgan de la raíz.
- Los roles y estados viajan en minúsculas: `administrador`, `ventas`, `deposito`, `pendiente`, `activo`, `inactivo`.
- Fechas en ISO 8601 UTC, por ejemplo `2026-12-05T14:30:00Z`.
- Dinero como string decimal con dos decimales, por ejemplo `"12500.00"` (Pydantic serializa `Decimal` así).
- IDs numéricos enteros.
- Errores con el formato `{"detail": "mensaje"}`.
- Códigos HTTP:
  - `200` consulta/actualización.
  - `201` creación.
  - `400` regla de negocio inválida.
  - `401` token ausente o inválido / credenciales incorrectas.
  - `403` rol insuficiente, usuario pendiente/inactivo o recurso ajeno.
  - `404` recurso inexistente.
  - `409` conflicto (stock insuficiente, email duplicado, envío ya existente).
  - `422` error de validación de Pydantic.
  - `429` rate limit.
  - `500` error inesperado.
- Listados simples. Si se pagina, usar `limit` y `offset` y devolver `items` + `total`.
- Swagger (`/docs`) es la verdad técnica de los schemas; `docs/api.md` es el contrato de trabajo.

## 10. Modelo de datos

- DER/DBML: [`docs/modelo.dbml`](modelo.dbml).
- El esquema está congelado.
- Las migraciones las hace únicamente P1.
- Nadie usa `create_all()`.
- Si falta un campo o una tabla, se coordina con P1 y se genera una migración nueva.
- No se edita una migración ya aplicada.

## 11. Decisiones cerradas

No volver a abrir estas decisiones sin hablarlo con el grupo:

- Sin `metodo_pago`.
- Sin estados de compra/venta ni cancelaciones.
- Sin `stock_resultante` en `MovimientoStock`.
- `Producto` sin `marca`, `presentacion` ni `SKU`.
- Envío simple: solo dirección y estado.
- `cliente_id` nullable + “Consumidor Final” calculado en la respuesta.
- `usuario.nombre` obligatorio, `rol` nullable y `estado` con default `pendiente`.
- PK compuesta en `detalle_compra` y `detalle_venta`.
- `envio.venta_id` como PK.

## 12. Flujo de trabajo

Ver [`CONTRIBUTING.md`](../CONTRIBUTING.md).
