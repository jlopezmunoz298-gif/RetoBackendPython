from app.repositories.transaction_repository import TransactionRepository


class TransactionService:
    """Logica para consultar historial de transacciones."""

    def __init__(self):
        self.transaction_repo = TransactionRepository()

    async def get_history(self, client_id: str) -> list[dict]:
        return await self.transaction_repo.find_by_client(client_id)
