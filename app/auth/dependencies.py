from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.auth.jwt_handler import decode_token
from app.repositories.client_repository import ClientRepository

security = HTTPBearer()


async def get_current_client(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """Extrae y valida el cliente del token JWT."""
    payload = decode_token(credentials.credentials)
    if payload is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido o expirado")

    client_id = payload.get("sub")
    if not client_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido")

    repo = ClientRepository()
    client = await repo.find_by_id(client_id)
    if not client:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Cliente no encontrado")

    return client


async def require_admin(client: dict = Depends(get_current_client)) -> dict:
    """Restringe acceso solo a admins."""
    if client.get("role") != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acceso denegado")
    return client
