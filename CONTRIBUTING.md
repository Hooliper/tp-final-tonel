# Cómo contribuir — Tonelclic

> Guía de trabajo del grupo Sodastereo. La fuente de verdad de las reglas de negocio es
> [`docs/decisiones.md`](docs/decisiones.md) y el contrato de endpoints es [`docs/api.md`](docs/api.md).

## Regla de oro

- `main` está protegida: **nadie pushea directo**.
- Todo cambio va por una rama y un **PR con al menos 1 aprobación**.
- P1 revisa los PRs de P2–P6.
- Los PRs de P1 los revisa P2 o P3.
- No se hace force push ni se borra `main`.
- Merge con **Squash and merge** y se elimina la rama.

## Ramas

Se crean desde `main` actualizado:

```bash
git switch main
git pull --rebase
git switch -c feat/auth
```

Nombres:

- `feat/<modulo>-<tema>` → `feat/auth`, `feat/catalog`, `feat/purchases-stock`, `feat/sales`, `feat/clients-shipments`.
- `fix/<tema>` → correcciones.
- `docs/<tema>` → documentación.
- `chore/<tema>` → infraestructura o configuración.

No usar ramas largas. Si una rama vive más de 2–3 días, se parte en PRs más chicos.

## Flujo de un cambio

1. Actualizar `main` y crear la rama.
2. Implementar **solo el módulo asignado**.
3. Correr los checks locales:
   ```bash
   docker compose exec api ruff check .
   docker compose up -d --build
   ```
4. Probar los endpoints del módulo en `/docs`.
5. Rebase con `main`:
   ```bash
   git fetch origin
   git rebase origin/main
   ```
6. Push y abrir PR:
   ```bash
   git push -u origin feat/auth
   ```
7. Completar el PR template, linkear el issue y pedir review.
8. Corregir comentarios, obtener la aprobación y hacer **Squash and merge**.
9. Borrar la rama (GitHub lo puede hacer solo) y actualizar local:
   ```bash
   git switch main
   git pull --rebase
   git fetch --prune
   ```

## Reglas de PR

- Un PR debe resolver **un módulo o una tarea concreta**.
- Idealmente menos de 300–400 líneas.
- No reformatear archivos que no son del módulo.
- No mezclar refactors con features.
- Actualizar [`docs/api.md`](docs/api.md) si se agrega o cambia un endpoint.
- Actualizar [`docs/decisiones.md`](docs/decisiones.md) si cambia una regla de negocio.
- No commitear `.env`, secretos ni archivos generados.
- No modificar `app/models/`, `alembic/` ni `app/db/` sin coordinar con P1.
- El PR debe describir qué cambia, cómo probarlo y qué endpoints toca.

## Revisión

- **P1** revisa todos los PRs de los módulos.
- Los PRs de **P1** los revisa **P2** o **P3**.
- El autor del PR no puede aprobarlo.
- Se aprueba solo si:
  - `ruff check .` pasa.
  - `docker compose up -d --build` funciona.
  - Los endpoints respetan roles y ownership.
  - No hay cambios de esquema sin coordinación.
  - La documentación está actualizada.
- Si hay cambios pedidos, se corrigen en la misma rama.
- Si un PR queda sin review más de 24 h, avisar en el grupo.

## Migraciones y modelos

- **P1 es el único dueño de `app/models/`, `app/db/` y `alembic/`.**
- Nunca se usa `create_all()`.
- Nunca se edita una migración ya aplicada.
- Si un módulo necesita un campo o tabla nueva:
  1. Avisar en el PR o en el grupo.
  2. P1 actualiza el modelo y genera la migración.
  3. P1 mergea la migración antes de que el módulo la use.
- El historial de Alembic debe ser lineal, con un solo `head`.
- Si aparecen dos heads, no mergear: avisar a P1.

## Dueños de archivos

| Área | Dueño |
|---|---|
| `app/models/`, `app/db/`, `alembic/` | P1 |
| `app/core/config.py`, `Dockerfile`, `docker-compose.yml`, `requirements.txt`, `pyproject.toml`, `README.md`, `app/seed.py` | P1 |
| `app/core/security.py`, `app/core/deps.py`, `app/core/rate_limit.py`, `app/routers/auth.py`, `app/routers/usuarios.py`, `app/schemas/usuario.py` | P2 |
| `app/routers/categorias.py`, `productos.py`, `proveedores.py`, `app/services/catalog.py` | P3 |
| `app/routers/compras.py`, `movimientos.py`, `ajustes.py`, `app/services/purchases.py`, `app/services/stock.py`, `app/schemas/compra.py`, `app/schemas/movimiento.py` | P4 |
| `app/routers/ventas.py`, `app/services/sales.py`, `app/schemas/venta.py` | P5 |
| `app/routers/clientes.py`, `envios.py`, `app/services/shipments.py`, `app/schemas/cliente.py`, `app/schemas/envio.py`, `app/seed_demo.py` | P6 |

Archivos compartidos:

- `app/main.py`: cada PR agrega solo su línea de `include_router`; P1 revisa.
- `app/core/deps.py`: lo define P2; los demás lo importan, no lo duplican.
- `app/services/stock.py`: lo define P4; P5 lo usa para ventas.
- `docs/api.md`: cada dueño actualiza sus filas; P1 revisa.
- `docs/decisiones.md`: lo mantiene P1; cambios por PR.
- `README.md`: lo mantiene P1; cambios por PR.

## Rutas por dueño

| Prefijo | Dueño |
|---|---|
| `/registro`, `/login`, `/me`, `/usuarios` | P2 |
| `/categorias`, `/productos`, `/proveedores` | P3 |
| `/compras`, `/movimientos`, `/ajustes` | P4 |
| `/ventas` | P5 |
| `/clientes`, `/envios`, `/ventas/{venta_id}/envio` | P6 |
| `/health` | P1 |

No se crean rutas fuera del prefijo asignado. Si hace falta una subruta compartida (por ejemplo, el envío dentro de `/ventas`), se coordina con el dueño del prefijo.

## Servicios compartidos

- **Auth:** `app/core/deps.py` expone `get_current_user`, `get_current_active_user` y `require_roles`.
- **Stock:** `app/services/stock.py` expone el bloqueo de productos, la validación de stock y el registro de movimientos. P4 lo implementa; P5 lo consume.
- **Ventas:** P5 no actualiza stock a mano; usa el servicio de P4.
- **Compras:** P4 no crea ventas; solo compras, ajustes y movimientos.

## Definition of Done

Un endpoint está terminado cuando:

- Está en [`docs/api.md`](docs/api.md).
- Respeta rol y ownership.
- Tiene schemas Pydantic y validaciones.
- Devuelve códigos HTTP y errores claros.
- No modifica el esquema sin P1.
- `ruff check .` pasa.
- `docker compose up -d --build` funciona.
- Se probó el flujo principal en `/docs`.
- La documentación quedó actualizada.
- El PR fue aprobado.

## Rutina del equipo

- **Daily de 15 minutos:** qué hice, qué voy a hacer, qué me bloquea.
- **GitHub Issues/Projects:** un issue por módulo, con checklist y responsable.
- **P1 después de cada merge:**
  ```bash
  docker compose up -d --build
  curl.exe http://localhost:8000/health
  docker compose exec api alembic current
  docker compose exec api ruff check .
  ```
- **Prueba limpia semanal:**
  ```bash
  docker compose down -v
  docker compose up -d --build
  ```
- **Bloqueos:** si algo lleva más de 2 horas trabado, se pide ayuda en el grupo.

## Comandos útiles

```bash
# Levantar todo
docker compose up -d --build

# Logs de la API
docker compose logs -f api

# Estado
docker compose ps

# Lint dentro del contenedor
docker compose exec api ruff check .

# Migración actual
docker compose exec api alembic current

# Detener sin borrar datos
docker compose down

# Resetear la base (¡borra datos!)
docker compose down -v
```

## Commits

Usar mensajes cortos y claros:

- `feat(auth): agregar login con JWT`
- `feat(catalog): CRUD de productos`
- `fix(sales): validar stock antes de descontar`
- `docs: actualizar contrato de API`
- `chore: configurar rate limiting`
- `test: agregar smoke test de ventas`

## No hacer

- Pushear directo a `main`.
- Mergear sin aprobación.
- Commitear `.env` o secretos.
- Usar `create_all()`.
- Editar migraciones aplicadas.
- Tocar el módulo de otro sin coordinar.
- Reformatear archivos ajenos.
- Agregar features que no están en el SRS.
- Duplicar la lógica de stock en ventas y compras.
