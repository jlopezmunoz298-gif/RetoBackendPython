from fastapi import APIRouter, Depends
from app.auth.dependencies import get_current_client
from app.services.fund_service import FundService
from app.schemas.fund import FundResponse, FundOperationResponse

router = APIRouter()


@router.get("/", response_model=list[FundResponse])
async def list_funds(client: dict = Depends(get_current_client)):
    """Lista todos los fondos disponibles."""
    service = FundService()
    funds = await service.get_all_funds()
    return [
        FundResponse(id=f["_id"], nombre=f["nombre"], monto_minimo=f["monto_minimo"], categoria=f["categoria"])
        for f in funds
    ]


@router.post("/{fund_id}/subscribe", response_model=FundOperationResponse)
async def subscribe_to_fund(fund_id: str, client: dict = Depends(get_current_client)):
    """Suscribe al cliente autenticado al fondo indicado."""
    service = FundService()
    result = await service.subscribe(client_id=str(client["_id"]), fund_id=fund_id)
    return result


@router.post("/{fund_id}/cancel", response_model=FundOperationResponse)
async def cancel_subscription(fund_id: str, client: dict = Depends(get_current_client)):
    """Cancela la suscripcion del cliente al fondo indicado."""
    service = FundService()
    result = await service.cancel(client_id=str(client["_id"]), fund_id=fund_id)
    return result
