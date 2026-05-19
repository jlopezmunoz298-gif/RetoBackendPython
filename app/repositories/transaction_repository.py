from app.database import get_db
from uuid import uuid4
from datetime import datetime


class TransactionRepository:
    """Acceso a datos de la coleccion transactions."""

    def __init__(self):
        self.collection = get_db().transactions

    async def create(self, client_id: str, fund_id: str, fund_name: str, tipo: str, monto: float) -> dict:
        transaction = {
            "_id": str(uuid4()),
            "client_id": client_id,
            "fund_id": fund_id,
            "fund_name": fund_name,
            "tipo": tipo,
            "monto": monto,
            "fecha": datetime.utcnow(),
        }
        await self.collection.insert_one(transaction)
        return transaction

    async def find_by_client(self, client_id: str) -> list[dict]:
        cursor = self.collection.find({"client_id": client_id}).sort("fecha", -1)
        return await cursor.to_list(length=500)
