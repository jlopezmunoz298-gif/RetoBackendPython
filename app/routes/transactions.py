from fastapi import APIRouter, Depends
from app.auth.dependencies import get_current_client
from app.services.transaction_service import TransactionService
from app.schemas.transaction import TransactionResponse

router = APIRouter()


@router.get("/", response_model=list[TransactionResponse])
async def get_transactions(client: dict = Depends(get_current_client)):
    """Retorna el historial de transacciones del cliente autenticado."""
    service = TransactionService()
    transactions = await service.get_history(client_id=str(client["_id"]))
    return [
        TransactionResponse(
            id=t["_id"],
            fund_id=t["fund_id"],
            fund_name=t["fund_name"],
            tipo=t["tipo"],
            monto=t["monto"],
            fecha=t["fecha"],
        )
        for t in transactions
    ]
