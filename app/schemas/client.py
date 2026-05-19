from pydantic import BaseModel, Field
from app.models.client import NotificationPreference, Role


class RegisterRequest(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=100)
    email: str = Field(..., min_length=5)
    telefono: str = Field(..., min_length=10, max_length=15)
    password: str = Field(..., min_length=6)
    preferencia_notificacion: NotificationPreference = NotificationPreference.EMAIL


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ClientResponse(BaseModel):
    id: str
    nombre: str
    email: str
    telefono: str
    saldo: float
    preferencia_notificacion: NotificationPreference
    role: Role
    fondos_suscritos: list[str] = []
