from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import connect_db, close_db
from app.routes import funds, transactions, auth
from app.exceptions.handlers import register_exception_handlers
from app.seed import seed_funds


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    await seed_funds()
    yield
    await close_db()


app = FastAPI(
    title="Fondos App - Gestión de Inversiones",
    description="API para gestión de fondos de inversión",
    version="1.0.0",
    lifespan=lifespan,
)

register_exception_handlers(app)

app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(funds.router, prefix="/api/funds", tags=["Fondos"])
app.include_router(transactions.router, prefix="/api/transactions", tags=["Transacciones"])


@app.get("/health")
async def health_check():
    return {"status": "ok"}
