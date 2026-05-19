import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from app.services.fund_service import FundService
from app.exceptions.business import InsufficientBalanceError, FundNotFoundError, AlreadySubscribedError, NotSubscribedError


@pytest.fixture
def fund_service():
    """Crea instancia de FundService con repos mockeados."""
    with patch("app.services.fund_service.ClientRepository") as mock_client_repo, \
         patch("app.services.fund_service.FundRepository") as mock_fund_repo, \
         patch("app.services.fund_service.TransactionRepository") as mock_tx_repo, \
         patch("app.services.fund_service.NotificationService") as mock_notif:

        service = FundService()
        service.client_repo = mock_client_repo()
        service.fund_repo = mock_fund_repo()
        service.transaction_repo = mock_tx_repo()
        service.notification_service = mock_notif()
        service.notification_service.send = AsyncMock()

        yield service


@pytest.fixture
def sample_client():
    return {
        "_id": "client_123",
        "nombre": "Juan Perez",
        "email": "juan@test.com",
        "telefono": "+573001234567",
        "saldo": 500000.0,
        "preferencia_notificacion": "email",
        "fondos_suscritos": [],
    }


@pytest.fixture
def sample_fund():
    return {
        "_id": "1",
        "nombre": "FPV_BTG_PACTUAL_RECAUDADORA",
        "monto_minimo": 75000,
        "categoria": "FPV",
    }


class TestSubscribe:
    @pytest.mark.asyncio
    async def test_subscribe_exitoso(self, fund_service, sample_client, sample_fund):
        """Cliente con saldo suficiente se suscribe correctamente."""
        fund_service.fund_repo.find_by_id = AsyncMock(return_value=sample_fund)
        fund_service.client_repo.find_by_id = AsyncMock(return_value=sample_client)
        fund_service.client_repo.update_balance = AsyncMock()
        fund_service.client_repo.add_fund_subscription = AsyncMock()
        fund_service.transaction_repo.create = AsyncMock()

        result = await fund_service.subscribe("client_123", "1")

        assert result["saldo_actual"] == 425000.0
        assert "FPV_BTG_PACTUAL_RECAUDADORA" in result["fondo"]
        fund_service.client_repo.update_balance.assert_called_once_with("client_123", 425000.0)
        fund_service.notification_service.send.assert_called_once()

    @pytest.mark.asyncio
    async def test_subscribe_saldo_insuficiente(self, fund_service, sample_client, sample_fund):
        """Rechaza suscripcion si el saldo es menor al monto minimo."""
        sample_client["saldo"] = 50000.0  # menor que los 75000 del fondo
        fund_service.fund_repo.find_by_id = AsyncMock(return_value=sample_fund)
        fund_service.client_repo.find_by_id = AsyncMock(return_value=sample_client)

        with pytest.raises(InsufficientBalanceError) as exc_info:
            await fund_service.subscribe("client_123", "1")

        assert "No tiene saldo disponible" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_subscribe_fondo_inexistente(self, fund_service):
        """Retorna error si el fondo no existe."""
        fund_service.fund_repo.find_by_id = AsyncMock(return_value=None)

        with pytest.raises(FundNotFoundError):
            await fund_service.subscribe("client_123", "99")

    @pytest.mark.asyncio
    async def test_subscribe_ya_suscrito(self, fund_service, sample_client, sample_fund):
        """No permite doble suscripcion al mismo fondo."""
        sample_client["fondos_suscritos"] = ["1"]
        fund_service.fund_repo.find_by_id = AsyncMock(return_value=sample_fund)
        fund_service.client_repo.find_by_id = AsyncMock(return_value=sample_client)

        with pytest.raises(AlreadySubscribedError):
            await fund_service.subscribe("client_123", "1")


class TestCancel:
    @pytest.mark.asyncio
    async def test_cancel_exitoso(self, fund_service, sample_client, sample_fund):
        """Cancela suscripcion y devuelve saldo."""
        sample_client["fondos_suscritos"] = ["1"]
        sample_client["saldo"] = 425000.0
        fund_service.fund_repo.find_by_id = AsyncMock(return_value=sample_fund)
        fund_service.client_repo.find_by_id = AsyncMock(return_value=sample_client)
        fund_service.client_repo.update_balance = AsyncMock()
        fund_service.client_repo.remove_fund_subscription = AsyncMock()
        fund_service.transaction_repo.create = AsyncMock()

        result = await fund_service.cancel("client_123", "1")

        assert result["saldo_actual"] == 500000.0
        fund_service.client_repo.update_balance.assert_called_once_with("client_123", 500000.0)

    @pytest.mark.asyncio
    async def test_cancel_no_suscrito(self, fund_service, sample_client, sample_fund):
        """No permite cancelar si no esta suscrito."""
        fund_service.fund_repo.find_by_id = AsyncMock(return_value=sample_fund)
        fund_service.client_repo.find_by_id = AsyncMock(return_value=sample_client)

        with pytest.raises(NotSubscribedError):
            await fund_service.cancel("client_123", "1")
