from flask import jsonify, request

from ..middlewares.auth import exigir_proprio_ou_admin_id
from ..middlewares.errors import AppError
from ..models import pedido_model
from ..services import notificacao_service
from ..utils.validators import STATUS_PEDIDO_VALIDOS, validar_itens_pedido


def criar():
    dados = request.get_json(silent=True)
    if not dados:
        raise AppError("Dados inválidos")

    usuario_id = dados.get("usuario_id")
    itens = dados.get("itens", [])

    if not usuario_id:
        raise AppError("Usuario ID é obrigatório")
    exigir_proprio_ou_admin_id(usuario_id)

    itens_validados = validar_itens_pedido(itens)

    try:
        resultado = pedido_model.criar(usuario_id, itens_validados)
    except pedido_model.ProdutoNaoEncontradoError as err:
        raise AppError(str(err), 400, {"sucesso": False})
    except pedido_model.EstoqueInsuficienteError as err:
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
    dados = request.get_json(silent=True) or {}
    novo_status = dados.get("status", "")

    if novo_status not in STATUS_PEDIDO_VALIDOS:
        raise AppError("Status inválido")

    pedido_model.atualizar_status(pedido_id, novo_status)
    notificacao_service.notificar_mudanca_status(pedido_id, novo_status)

    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200
