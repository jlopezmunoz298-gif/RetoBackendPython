from app.repositories.client_repository import ClientRepository
from app.repositories.fund_repository import FundRepository
from app.repositories.transaction_repository import TransactionRepository
from app.services.notification_service import NotificationService
from app.exceptions.business import InsufficientBalanceError, FundNotFoundError, AlreadySubscribedError, NotSubscribedError


class FundService:
    """Logica de negocio para operaciones con fondos."""

    def __init__(self):
        self.client_repo = ClientRepository()
        self.fund_repo = FundRepository()
        self.transaction_repo = TransactionRepository()
        self.notification_service = NotificationService()

    async def subscribe(self, client_id: str, fund_id: str) -> dict:
        """
        Suscribe un cliente a un fondo.
        Valida saldo disponible y monto minimo del fondo.
        """
        fund = await self.fund_repo.find_by_id(fund_id)
        if not fund:
            raise FundNotFoundError(fund_id)

        client = await self.client_repo.find_by_id(client_id)

        # Ya esta suscrito?
        if fund_id in client.get("fondos_suscritos", []):
            raise AlreadySubscribedError(fund["nombre"])

        # Saldo suficiente?
        if client["saldo"] < fund["monto_minimo"]:
            raise InsufficientBalanceError(fund["nombre"])

        # Descontar saldo y registrar suscripcion
        nuevo_saldo = client["saldo"] - fund["monto_minimo"]
        await self.client_repo.update_balance(client_id, nuevo_saldo)
        await self.client_repo.add_fund_subscription(client_id, fund_id)

        # Registrar transaccion
        await self.transaction_repo.create(
            client_id=client_id,
            fund_id=fund_id,
            fund_name=fund["nombre"],
            tipo="apertura",
            monto=fund["monto_minimo"],
        )

        # Notificar
        await self.notification_service.send(
            client=client,
            message=f"Se ha suscrito exitosamente al fondo {fund['nombre']} por COP ${fund['monto_minimo']:,.0f}",
        )

        return {
            "mensaje": f"Suscripción exitosa al fondo {fund['nombre']}",
            "saldo_actual": nuevo_saldo,
            "fondo": fund["nombre"],
        }

    async def cancel(self, client_id: str, fund_id: str) -> dict:
        """
        Cancela la suscripcion a un fondo.
        Retorna el monto minimo al saldo del cliente.
        """
        fund = await self.fund_repo.find_by_id(fund_id)
        if not fund:
            raise FundNotFoundError(fund_id)

        client = await self.client_repo.find_by_id(client_id)

        if fund_id not in client.get("fondos_suscritos", []):
            raise NotSubscribedError(fund["nombre"])

        # Devolver saldo
        nuevo_saldo = client["saldo"] + fund["monto_minimo"]
        await self.client_repo.update_balance(client_id, nuevo_saldo)
        await self.client_repo.remove_fund_subscription(client_id, fund_id)

        # Registrar transaccion
        await self.transaction_repo.create(
            client_id=client_id,
            fund_id=fund_id,
            fund_name=fund["nombre"],
            tipo="cancelacion",
            monto=fund["monto_minimo"],
        )

        return {
            "mensaje": f"Cancelación exitosa del fondo {fund['nombre']}",
            "saldo_actual": nuevo_saldo,
            "fondo": fund["nombre"],
        }

    async def get_all_funds(self) -> list[dict]:
        return await self.fund_repo.find_all()
