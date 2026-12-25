from flask import jsonify, request

from ..middlewares.errors import AppError
from ..models import produto_model
from ..utils.validators import validar_filtro_preco, validar_produto, validar_termo_busca


def _obter_produto(produto_id, payload=None):
    produto = produto_model.buscar_por_id(produto_id)
    if not produto:
        raise AppError("Produto não encontrado", 404, payload)
    return produto


def listar():
    produtos = produto_model.listar_todos()
    return jsonify({"dados": produtos, "sucesso": True}), 200


def buscar(produto_id):
    produto = _obter_produto(produto_id, {"sucesso": False})
    return jsonify({"dados": produto, "sucesso": True}), 200


def criar():
    dados = request.get_json(silent=True)
    produto = validar_produto(dados)
    produto_id = produto_model.criar(**produto)
    return jsonify({"dados": {"id": produto_id}, "sucesso": True, "mensagem": "Produto criado"}), 201


def atualizar(produto_id):
    _obter_produto(produto_id)

    dados = request.get_json(silent=True)
    produto = validar_produto(dados)
    produto_model.atualizar(produto_id, **produto)
    return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200


def deletar(produto_id):
    _obter_produto(produto_id)

    if not produto_model.deletar_sem_pedidos(produto_id):
        _obter_produto(produto_id)  # outra requisição pode ter removido o produto: 404
        raise AppError("Produto possui pedidos associados e não pode ser removido", 400)

    return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200


def buscar_todos():
    termo = validar_termo_busca(request.args.get("q", ""))
    categoria = request.args.get("categoria") or None
    preco_min = validar_filtro_preco(request.args.get("preco_min"))
    preco_max = validar_filtro_preco(request.args.get("preco_max"))

    resultados = produto_model.buscar(termo, categoria, preco_min, preco_max)
    return jsonify({"dados": resultados, "total": len(resultados), "sucesso": True}), 200
