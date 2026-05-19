from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from enum import Enum
from typing import Optional


class TransactionType(str, Enum):
    APERTURA = "apertura"
    CANCELACION = "cancelacion"


class Transaction(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: Optional[str] = Field(None, alias="_id")
    client_id: str
    fund_id: str
    fund_name: str
    tipo: TransactionType
    monto: float
    fecha: datetime = Field(default_factory=datetime.utcnow)
