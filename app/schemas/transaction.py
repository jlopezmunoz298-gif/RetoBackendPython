from pydantic import BaseModel
from datetime import datetime


class TransactionResponse(BaseModel):
    id: str
    fund_id: str
    fund_name: str
    tipo: str
    monto: float
    fecha: datetime
