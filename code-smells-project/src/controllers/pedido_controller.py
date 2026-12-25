from flask import jsonify, request

from ..constants import STATUS_PEDIDO_VALIDOS
from ..middlewares.auth import exigir_proprio_ou_admin_id
from ..middlewares.errors import AppError
from ..models import pedido_model, usuario_model
from ..services import notificacao_service
from ..utils.validators import (
    objeto_ou_vazio,
    validar_itens_pedido,
    validar_objeto,
    validar_usuario_id,
)


def criar():
    dados = validar_objeto(request.get_json(silent=True))
    usuario_id = validar_usuario_id(dados.get("usuario_id"))
    exigir_proprio_ou_admin_id(usuario_id)
    itens = validar_itens_pedido(dados.get("itens", []))

    if not usuario_model.buscar_por_id(usuario_id):
        raise AppError("Usuário não encontrado", 400, {"sucesso": False})

    try:
        resultado = pedido_model.criar(usuario_id, itens)
    except (pedido_model.ProdutoNaoEncontradoError, pedido_model.EstoqueInsuficienteError) as err:
        raise AppError(str(err), 400, {"sucesso": False})

    notificacao_service.notificar_novo_pedido(resultado["pedido_id"], usuario_id)

    return jsonify({
        "dados": resultado,
        "sucesso": True,
        "mensagem": "Pedido criado com sucesso",
    }), 201


def listar_por_usuario(usuario_id):
    pedidos = pedido_model.listar_por_usuario(usuario_id)
    return jsonify({"dados": pedidos, "sucesso": True}), 200


def listar_todos():
    pedidos = pedido_model.listar_todos()
    return jsonify({"dados": pedidos, "sucesso": True}), 200


def atualizar_status(pedido_id):
    dados = objeto_ou_vazio(request.get_json(silent=True))
    novo_status = dados.get("status", "")

    if novo_status not in STATUS_PEDIDO_VALIDOS:
        raise AppError("Status inválido")

    if not pedido_model.atualizar_status(pedido_id, novo_status):
        raise AppError("Pedido não encontrado", 404)
    notificacao_service.notificar_mudanca_status(pedido_id, novo_status)

    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200
