from app.database import get_db
from typing import Optional


class FundRepository:
    """Acceso a datos de la coleccion funds."""

    def __init__(self):
        self.collection = get_db().funds

    async def find_by_id(self, fund_id: str) -> Optional[dict]:
        return await self.collection.find_one({"_id": fund_id})

    async def find_all(self) -> list[dict]:
        cursor = self.collection.find({})
        return await cursor.to_list(length=100)
