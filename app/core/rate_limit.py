from fastapi import Request
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

# Límites por IP. Al superarlos la API responde 429.
LIMITE_LOGIN = "5/minute"
LIMITE_REGISTRO = "3/minute"


def rate_limit_handler(request: Request, exc: RateLimitExceeded) -> JSONResponse:
    """Responde 429 con el formato de errores del proyecto: {"detail": "..."}."""
    return JSONResponse(
        status_code=429,
        content={"detail": "Demasiados intentos. Probá de nuevo en un minuto."},
    )
