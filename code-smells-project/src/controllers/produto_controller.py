from flask import jsonify, request

from ..middlewares.errors import AppError
from ..models import produto_model
from ..utils.validators import validar_produto


def listar():
    produtos = produto_model.listar_todos()
    return jsonify({"dados": produtos, "sucesso": True}), 200


def buscar(produto_id):
    produto = produto_model.buscar_por_id(produto_id)
    if not produto:
        raise AppError("Produto não encontrado", 404, {"sucesso": False})
    return jsonify({"dados": produto, "sucesso": True}), 200


def criar():
    dados = request.get_json(silent=True)
    produto = validar_produto(dados)
    produto_id = produto_model.criar(**produto)
    return jsonify({"dados": {"id": produto_id}, "sucesso": True, "mensagem": "Produto criado"}), 201


def atualizar(produto_id):
    if not produto_model.buscar_por_id(produto_id):
        raise AppError("Produto não encontrado", 404)

    dados = request.get_json(silent=True)
    produto = validar_produto(dados)
    produto_model.atualizar(produto_id, **produto)
    return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200


def deletar(produto_id):
    if not produto_model.buscar_por_id(produto_id):
        raise AppError("Produto não encontrado", 404)
    if produto_model.possui_itens_pedido(produto_id):
        raise AppError("Produto possui pedidos associados e não pode ser removido", 400)

    produto_model.deletar(produto_id)
    return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200


def buscar_todos():
    termo = request.args.get("q", "")
    categoria = request.args.get("categoria") or None
    preco_min = request.args.get("preco_min")
    preco_max = request.args.get("preco_max")

    try:
        preco_min = float(preco_min) if preco_min else None
        preco_max = float(preco_max) if preco_max else None
    except ValueError:
        raise AppError("preco_min e preco_max devem ser numéricos")

    resultados = produto_model.buscar(termo, categoria, preco_min, preco_max)
    return jsonify({"dados": resultados, "total": len(resultados), "sucesso": True}), 200
