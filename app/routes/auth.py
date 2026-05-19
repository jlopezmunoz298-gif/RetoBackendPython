from fastapi import APIRouter
from bson import ObjectId
from app.schemas.client import RegisterRequest, LoginRequest, TokenResponse, ClientResponse
from app.repositories.client_repository import ClientRepository
from app.auth.jwt_handler import hash_password, verify_password, create_access_token
from app.exceptions.business import InvalidCredentialsError, EmailAlreadyExistsError

router = APIRouter()


@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(body: RegisterRequest):
    """Registra un nuevo cliente con saldo inicial de COP $500.000."""
    repo = ClientRepository()

    existing = await repo.find_by_email(body.email)
    if existing:
        raise EmailAlreadyExistsError()

    client_data = {
        "_id": str(ObjectId()),
        "nombre": body.nombre,
        "email": body.email,
        "telefono": body.telefono,
        "password_hash": hash_password(body.password),
        "saldo": 500000.0,
        "preferencia_notificacion": body.preferencia_notificacion.value,
        "role": "client",
        "fondos_suscritos": [],
    }

    await repo.create(client_data)

    token = create_access_token({"sub": client_data["_id"], "role": "client"})
    return TokenResponse(access_token=token)


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest):
    """Autentica al cliente y retorna un JWT."""
    repo = ClientRepository()
    client = await repo.find_by_email(body.email)

    if not client or not verify_password(body.password, client["password_hash"]):
        raise InvalidCredentialsError()

    token = create_access_token({"sub": str(client["_id"]), "role": client.get("role", "client")})
    return TokenResponse(access_token=token)
