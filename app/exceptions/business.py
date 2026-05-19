class BusinessError(Exception):
    """Base para errores de logica de negocio."""

    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class InsufficientBalanceError(BusinessError):
    def __init__(self, fund_name: str):
        super().__init__(
            f"No tiene saldo disponible para vincularse al fondo {fund_name}",
            status_code=400,
        )


class FundNotFoundError(BusinessError):
    def __init__(self, fund_id: str):
        super().__init__(f"Fondo con id '{fund_id}' no existe", status_code=404)


class AlreadySubscribedError(BusinessError):
    def __init__(self, fund_name: str):
        super().__init__(f"Ya se encuentra suscrito al fondo {fund_name}", status_code=409)


class NotSubscribedError(BusinessError):
    def __init__(self, fund_name: str):
        super().__init__(f"No está suscrito al fondo {fund_name}", status_code=400)


class InvalidCredentialsError(BusinessError):
    def __init__(self):
        super().__init__("Credenciales inválidas", status_code=401)


class EmailAlreadyExistsError(BusinessError):
    def __init__(self):
        super().__init__("El email ya se encuentra registrado", status_code=409)
