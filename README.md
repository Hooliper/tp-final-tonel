# Tonelclic — TP Final Backend

**Grupo:** Sodastereo

Sistema de gestión para un comercio de bebidas: catálogo, stock, compras a proveedores, ventas, clientes y envíos.

Este repositorio corresponde al trabajo práctico final del Bootcamp Python Backend. La meta es un MVP de validación: que el dominio y la arquitectura funcionen de punta a punta, cumpliendo el checklist técnico del curso.

## Stack

- FastAPI + SQLAlchemy 2.0
- PostgreSQL 16
- Alembic
- PyJWT + bcrypt
- slowapi
- Pydantic Settings
- Ruff
- Docker Compose

## Documentación

- [Decisiones y reglas de negocio](docs/decisiones.md)
- [Contrato de API](docs/api.md)
- [Modelo de datos (DBML)](docs/modelo.dbml)
- [Cómo contribuir](CONTRIBUTING.md)

## Requisitos

- Docker Desktop
- Git

## Levantar el proyecto

```bash
git clone https://github.com/Hooliper/tp-final-tonel.git
cd tp-final-tonel
docker compose up -d --build
```

No hace falta crear un `.env` para desarrollo: `docker-compose.yml` trae valores por defecto. Si querés personalizar algo:

```powershell
Copy-Item .env.example .env
```

```bash
cp .env.example .env
```

## URLs

- API: http://localhost:8000
- Swagger: http://localhost:8000/docs
- Health: http://localhost:8000/health
- Health de base de datos: http://localhost:8000/health/db
- Adminer (opcional): `docker compose --profile tools up -d` → http://localhost:8080

## Primer usuario

Al iniciar, el contenedor de la API aplica las migraciones y ejecuta el seed del administrador (`app.seed`). Se crea un administrador con `ADMIN_EMAIL` y `ADMIN_PASSWORD` (por defecto `admin@tonel.com` / `admin1234`). Cambiá esos valores en `.env` para producción.

Los datos de demo **no se cargan automáticamente**; ver [Datos de demo](#datos-de-demo).

## Datos de demo

El script de demo (`app.seed_demo`) no se ejecuta al iniciar los contenedores. Con la API levantada y la base migrada, cargalo manualmente:

```bash
docker compose exec -T api python -m app.seed_demo
```

Es idempotente: se puede ejecutar más de una vez sin duplicar datos; solo crea lo que falta. En una base limpia imprime:

```text
Seed demo completado: {'usuarios': 3, 'categorias': 3, 'proveedores': 3, 'productos': 4, 'clientes': 2, 'compras': 1, 'ventas': 2}
```

Si querés una demo desde cero:

```bash
docker compose down -v
docker compose up -d --build
docker compose exec -T api python -m app.seed_demo
```

### Usuarios demo

| Email | Contraseña | Rol | Estado |
|---|---|---|---|
| `admin@tonel.com` | `admin1234` | administrador | activo (lo crea `app.seed`) |
| `ventas@tonel.com` | `ventas1234` | ventas | activo |
| `deposito@tonel.com` | `deposito1234` | deposito | activo |
| `pendiente@tonel.com` | `pendiente1234` | — | pendiente |

### Datos que carga

- 3 categorías: Vinos, Cervezas y Destilados.
- 3 proveedores: 2 activos y 1 inactivo.
- 4 productos: 3 activos y 1 inactivo. **IPA Artesanal Lata 473ml** queda con stock 2 y mínimo 10, por lo que aparece en `GET /productos/stock-bajo`.
- 2 clientes: 1 activo y 1 inactivo.
- 1 compra con su movimiento de entrada.
- 2 ventas: una con cliente y envío `pendiente`; otra "Consumidor Final" con envío `en_camino`.
- Los movimientos de stock correspondientes a la compra y las ventas.

## Comandos útiles

```bash
# Ver logs de la API
docker compose logs -f api

# Ver el estado de los servicios
docker compose ps

# Cargar datos de demo (no se ejecuta solo)
docker compose exec -T api python -m app.seed_demo

# Detener sin borrar la base
docker compose down

# Detener y borrar la base (¡pierde los datos!)
docker compose down -v
```

## Migraciones

La fuente de verdad del esquema es Alembic. Nunca se usa `create_all()`.

```bash
# Aplicar migraciones
docker compose exec api alembic upgrade head

# Ver la revisión actual
docker compose exec api alembic current

# Crear una migración (solo P1, dueño de las migraciones)
docker compose exec api alembic revision --autogenerate -m "descripcion"
```

## Lint

```bash
docker compose exec api ruff check .
```

## Estructura

```
app/
  main.py
  core/        # configuración y utilidades transversales
  db/          # Base, engine y sesión
  models/      # modelos SQLAlchemy
  schemas/     # schemas Pydantic
  routers/     # endpoints
  services/    # lógica de negocio
alembic/       # migraciones
docs/          # SRS, presentación, propuesta, DBML y documentación de equipo
```

## Modelo de datos

El DER/DBML está en [`docs/modelo.dbml`](docs/modelo.dbml). La fuente de verdad del esquema es Alembic.

## Equipo y flujo de trabajo

Ver [`CONTRIBUTING.md`](CONTRIBUTING.md). Resumen:

- `main` está protegida: nadie pushea directo, todo va por PR con al menos una aprobación.
- Antes de pedir review: `ruff check .` y probar `docker compose up -d --build`.
- Solo P1 genera migraciones de Alembic.
- `.env` no se commitea. Los valores por defecto de Compose son solo para desarrollo.
- Si se cambia el esquema, avisar en el PR para que P1 genere la migración.

## Estado

- [x] Esqueleto del proyecto
- [x] Docker Compose con PostgreSQL y API
- [x] Configuración con Pydantic Settings
- [x] Alembic configurado
- [x] Healthchecks
- [x] Modelos y migración inicial
- [x] Autenticación y roles
- [x] Catálogo, compras, ventas y stock
- [x] Clientes y envíos
- [x] Seed del administrador
- [x] Documentación de equipo y contrato de API
- [x] Datos de demo
