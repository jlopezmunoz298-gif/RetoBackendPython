import logging

logger = logging.getLogger(__name__)


class NotificationService:
    """
    Servicio de notificaciones por email o SMS.
    En un entorno productivo se conectaria a SES/SNS o un proveedor externo.
    Para la prueba tecnica, simula el envio logueando el mensaje.
    """

    async def send(self, client: dict, message: str):
        preferencia = client.get("preferencia_notificacion", "email")
        destino = client["email"] if preferencia == "email" else client["telefono"]

        try:
            self._dispatch(preferencia, destino, message)
        except Exception as e:
            logger.warning(f"Error enviando notificacion ({preferencia}): {e}")

    def _dispatch(self, canal: str, destino: str, message: str):
        # TODO: integrar con SES (email) o SNS (sms) en produccion
        logger.info(f"[NOTIFICACION][{canal.upper()}] Para: {destino} | Mensaje: {message}")
        sns.publish(
            PhoneNumber=phone,
            Message=message,
        )
