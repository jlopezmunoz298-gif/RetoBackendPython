from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from enum import Enum


class NotificationPreference(str, Enum):
    EMAIL = "email"
    SMS = "sms"


class Role(str, Enum):
    CLIENT = "client"
    ADMIN = "admin"


class ClientInDB(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: Optional[str] = Field(None, alias="_id")
    nombre: str
    email: str
    telefono: str
    password_hash: str
    saldo: float = 500000.0
    preferencia_notificacion: NotificationPreference = NotificationPreference.EMAIL
    role: Role = Role.CLIENT
    fondos_suscritos: list[str] = []
