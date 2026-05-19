from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.exceptions.business import BusinessError


def register_exception_handlers(app: FastAPI):
    """Registra los handlers globales de excepciones."""

    @app.exception_handler(BusinessError)
    async def business_error_handler(request: Request, exc: BusinessError):
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": exc.message},
        )

    @app.exception_handler(Exception)
    async def generic_error_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content={"error": "Error interno del servidor"},
        )
