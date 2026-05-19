import pytest
from unittest.mock import patch, AsyncMock
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.auth.jwt_handler import create_access_token


@pytest.fixture
def auth_headers():
    """Genera headers con un token valido para testing."""
    token = create_access_token({"sub": "client_123", "role": "client"})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def mock_db():
    """Mock de la base de datos para tests de integracion."""
    with patch("app.database.get_db") as mock:
        db = mock.return_value
        yield db


class TestAuthRoutes:
    @pytest.mark.asyncio
    async def test_register_nuevo_cliente(self):
        """Registra un cliente y retorna token."""
        with patch("app.routes.auth.ClientRepository") as MockRepo:
            repo = MockRepo.return_value
            repo.find_by_email = AsyncMock(return_value=None)
            repo.create = AsyncMock(return_value="new_id")

            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.post("/api/auth/register", json={
                    "nombre": "Maria Garcia",
                    "email": "maria@test.com",
                    "telefono": "+573009876543",
                    "password": "segura123",
                    "preferencia_notificacion": "email",
                })

            assert response.status_code == 201
            assert "access_token" in response.json()

    @pytest.mark.asyncio
    async def test_register_email_duplicado(self):
        """Rechaza registro con email ya existente."""
        with patch("app.routes.auth.ClientRepository") as MockRepo:
            repo = MockRepo.return_value
            repo.find_by_email = AsyncMock(return_value={"_id": "existing"})

            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.post("/api/auth/register", json={
                    "nombre": "Maria Garcia",
                    "email": "maria@test.com",
                    "telefono": "+573009876543",
                    "password": "segura123",
                    "preferencia_notificacion": "email",
                })

            assert response.status_code == 409


class TestFundRoutes:
    @pytest.mark.asyncio
    async def test_list_funds(self, auth_headers):
        """Lista fondos disponibles para cliente autenticado."""
        mock_client = {
            "_id": "client_123",
            "nombre": "Test",
            "email": "t@t.com",
            "saldo": 500000,
            "role": "client",
            "fondos_suscritos": [],
        }
        mock_funds = [
            {"_id": "1", "nombre": "FPV_BTG_PACTUAL_RECAUDADORA", "monto_minimo": 75000, "categoria": "FPV"},
        ]

        with patch("app.auth.dependencies.ClientRepository") as MockClientRepo, \
             patch("app.routes.funds.FundService") as MockFundService:

            MockClientRepo.return_value.find_by_id = AsyncMock(return_value=mock_client)
            MockFundService.return_value.get_all_funds = AsyncMock(return_value=mock_funds)

            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/api/funds/", headers=auth_headers)

            assert response.status_code == 200
            data = response.json()
            assert len(data) == 1
            assert data[0]["nombre"] == "FPV_BTG_PACTUAL_RECAUDADORA"

    @pytest.mark.asyncio
    async def test_requiere_autenticacion(self):
        """Endpoints protegidos retornan 401 sin token."""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/api/funds/")

        assert response.status_code == 401
