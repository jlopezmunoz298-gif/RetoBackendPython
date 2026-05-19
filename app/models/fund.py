from pydantic import BaseModel, Field, ConfigDict
from typing import Optional


class Fund(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str = Field(..., alias="_id")
    nombre: str
    monto_minimo: float
    categoria: str  # FPV o FIC
