from fastapi import FastAPI
from slowapi.errors import RateLimitExceeded

from app.core.config import get_settings
from app.core.rate_limit import limiter, rate_limit_handler
from app.routers.ajustes import router as ajustes_router
from app.routers.auth import router as auth_router
from app.routers.catalog import router as catalog_router
from app.routers.clientes import router as clientes_router
from app.routers.compras import router as compras_router
from app.routers.envios import router as envios_router
from app.routers.health import router as health_router
from app.routers.movimientos import router as movimientos_router
from app.routers.usuarios import router as usuarios_router
from app.routers.ventas import router as ventas_router

settings = get_settings()

app = FastAPI(
    title="Tonelclic API",
    description="Sistema de gestión para un comercio de bebidas.",
    version="0.1.0",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, rate_limit_handler)

app.include_router(health_router)
app.include_router(auth_router)
app.include_router(usuarios_router)
app.include_router(catalog_router)
app.include_router(clientes_router)
app.include_router(compras_router)
app.include_router(ventas_router)
app.include_router(ajustes_router)
app.include_router(movimientos_router)
app.include_router(envios_router)

@app.get("/", tags=["root"])
def root() -> dict[str, str]:
    return {
        "name": "Tonelclic API",
        "version": "0.1.0",
        "environment": settings.environment,
        "docs": "/docs",
    }
