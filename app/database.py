from motor.motor_asyncio import AsyncIOMotorClient
from app.config import get_settings

_client = None
_db = None


async def connect_db():
    """Inicializa la conexion a MongoDB Atlas."""
    global _client, _db
    settings = get_settings()
    _client = AsyncIOMotorClient(settings.MONGODB_URI)
    _db = _client[settings.DATABASE_NAME]

    # Indices para optimizar queries frecuentes
    await _db.transactions.create_index([("client_id", 1), ("fecha", -1)])
    await _db.clients.create_index("email", unique=True)


async def close_db():
    """Cierra la conexion a la base de datos."""
    global _client
    if _client:
        _client.close()


def get_db():
    """Retorna la instancia actual de la DB."""
    if _db is None:
        raise RuntimeError("La base de datos no ha sido inicializada")
    return _db
