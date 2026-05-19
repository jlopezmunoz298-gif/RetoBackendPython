from app.database import get_db
from typing import Optional


class ClientRepository:
    """Acceso a datos de la coleccion clients."""

    def __init__(self):
        self.collection = get_db().clients

    async def find_by_id(self, client_id: str) -> Optional[dict]:
        return await self.collection.find_one({"_id": client_id})

    async def find_by_email(self, email: str) -> Optional[dict]:
        return await self.collection.find_one({"email": email})

    async def create(self, client_data: dict) -> str:
        result = await self.collection.insert_one(client_data)
        return str(result.inserted_id)

    async def update_balance(self, client_id: str, nuevo_saldo: float):
        await self.collection.update_one(
            {"_id": client_id},
            {"$set": {"saldo": nuevo_saldo}}
        )

    async def add_fund_subscription(self, client_id: str, fund_id: str):
        await self.collection.update_one(
            {"_id": client_id},
            {"$addToSet": {"fondos_suscritos": fund_id}}
        )

    async def remove_fund_subscription(self, client_id: str, fund_id: str):
        await self.collection.update_one(
            {"_id": client_id},
            {"$pull": {"fondos_suscritos": fund_id}}
        )
