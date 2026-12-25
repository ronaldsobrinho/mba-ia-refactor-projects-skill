import logging

from ..constants import STATUS_APROVADO, STATUS_CANCELADO

logger = logging.getLogger(__name__)


def notificar_novo_pedido(pedido_id, usuario_id):
    logger.info("Pedido %s criado para usuario_id=%s", pedido_id, usuario_id)


def notificar_mudanca_status(pedido_id, novo_status):
    if novo_status == STATUS_APROVADO:
        logger.info("Pedido %s aprovado; preparar envio", pedido_id)
    elif novo_status == STATUS_CANCELADO:
        logger.info("Pedido %s cancelado; devolver estoque", pedido_id)
