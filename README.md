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

Al iniciar, el contenedor de la API aplica las migraciones y ejecuta el seed. Se crea un administrador con `ADMIN_EMAIL` y `ADMIN_PASSWORD` (por defecto `admin@tonel.com` / `admin1234`). Cambiá esos valores en `.env` para producción.

## Comandos útiles

```bash
# Ver logs de la API
docker compose logs -f api

# Ver el estado de los servicios
docker compose ps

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
- [ ] Autenticación y roles
- [ ] Catálogo, compras, ventas y stock
- [ ] Clientes y envíos
- [x] Seed del administrador
- [x] Documentación de equipo y contrato de API
- [ ] Datos de demo
