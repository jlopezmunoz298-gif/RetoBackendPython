from pydantic import BaseModel


class FundResponse(BaseModel):
    id: str
    nombre: str
    monto_minimo: float
    categoria: str


class SubscribeRequest(BaseModel):
    """Body para suscripcion. Por ahora vacio, el fund_id va en la URL."""
    pass


class FundOperationResponse(BaseModel):
    mensaje: str
    saldo_actual: float
    fondo: str
