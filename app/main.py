from fastapi import FastAPI
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.core.config import get_settings
from app.core.rate_limit import limiter
from app.routers.auth import router as auth_router
from app.routers.health import router as health_router
from app.routers.usuarios import router as usuarios_router

settings = get_settings()

app = FastAPI(
    title="Tonelclic API",
    description="Sistema de gestión para un comercio de bebidas.",
    version="0.1.0",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.include_router(health_router)
app.include_router(auth_router)
app.include_router(usuarios_router)


@app.get("/", tags=["root"])
def root() -> dict[str, str]:
    return {
        "name": "Tonelclic API",
        "version": "0.1.0",
        "environment": settings.environment,
        "docs": "/docs",
    }