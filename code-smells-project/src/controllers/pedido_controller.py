import logging

from flask import jsonify, request

from src.middlewares.error_handler import AppError
from src.models import pedido_model
from src.utils.validators import STATUS_PEDIDO_VALIDOS

logger = logging.getLogger(__name__)


def criar_pedido():
    dados = request.get_json()
    if not dados:
        raise AppError("Dados inválidos", 400)

    usuario_id = dados.get("usuario_id")
    itens = dados.get("itens", [])

    if not usuario_id:
        raise AppError("Usuario ID é obrigatório", 400)
    if not itens or len(itens) == 0:
        raise AppError("Pedido deve ter pelo menos 1 item", 400)

    resultado = pedido_model.criar(usuario_id, itens)

    if "erro" in resultado:
        raise AppError(resultado["erro"], 400, {"sucesso": False})

    logger.info("Pedido %s criado para usuario %s", resultado["pedido_id"], usuario_id)
    logger.info("Notificação simulada: email, SMS e push de confirmação de pedido enviados")

    return jsonify(
        {
            "dados": resultado,
            "sucesso": True,
            "mensagem": "Pedido criado com sucesso",
        }
    ), 201


def listar_pedidos_usuario(usuario_id):
    pedidos = pedido_model.listar_por_usuario(usuario_id)
    return jsonify({"dados": pedidos, "sucesso": True}), 200


def listar_todos_pedidos():
    pedidos = pedido_model.listar_todos()
    return jsonify({"dados": pedidos, "sucesso": True}), 200


def atualizar_status_pedido(pedido_id):
    dados = request.get_json()
    novo_status = dados.get("status", "")

    if novo_status not in STATUS_PEDIDO_VALIDOS:
        raise AppError("Status inválido", 400)

    pedido_model.atualizar_status(pedido_id, novo_status)

    if novo_status == "aprovado":
        logger.info("Pedido %s aprovado. Preparar envio.", pedido_id)
    if novo_status == "cancelado":
        logger.info("Pedido %s cancelado. Devolver estoque.", pedido_id)

    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200
