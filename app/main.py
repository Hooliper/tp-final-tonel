from fastapi import FastAPI
from app.routers.auth import router as auth_router
from app.core.config import get_settings
from app.routers.health import router as health_router

settings = get_settings()

app = FastAPI(
    title="Tonelclic API",
    description="Sistema de gestión para un comercio de bebidas.",
    version="0.1.0",
)

app.include_router(health_router)
app.include_router(auth_router)

@app.get("/", tags=["root"])
def root() -> dict[str, str]:
    return {
        "name": "Tonelclic API",
        "version": "0.1.0",
        "environment": settings.environment,
        "docs": "/docs",
    }
