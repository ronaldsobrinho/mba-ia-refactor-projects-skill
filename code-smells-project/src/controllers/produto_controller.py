import logging

from flask import jsonify, request

from src.middlewares.error_handler import AppError
from src.models import produto_model
from src.utils import validators

logger = logging.getLogger(__name__)


def listar_produtos():
    produtos = produto_model.listar_todos()
    logger.info("Listando %s produtos", len(produtos))
    return jsonify({"dados": produtos, "sucesso": True}), 200


def buscar_produto(produto_id):
    produto = produto_model.buscar_por_id(produto_id)
    if not produto:
        raise AppError("Produto não encontrado", 404, {"sucesso": False})
    return jsonify({"dados": produto, "sucesso": True}), 200


def criar_produto():
    dados = request.get_json()
    if not dados:
        raise AppError("Dados inválidos", 400)

    erros = validators.validar_campos_obrigatorios_produto(dados)
    if erros:
        raise AppError(erros[0], 400)

    nome = dados["nome"]
    descricao = dados.get("descricao", "")
    preco = dados["preco"]
    estoque = dados["estoque"]
    categoria = dados.get("categoria", "geral")

    erros = validators.validar_preco_estoque(preco, estoque)
    if erros:
        raise AppError(erros[0], 400)

    erros = validators.validar_nome_categoria_produto(nome, categoria)
    if erros:
        raise AppError(erros[0], 400)

    produto_id = produto_model.criar(nome, descricao, preco, estoque, categoria)
    logger.info("Produto criado com ID: %s", produto_id)
    return jsonify({"dados": {"id": produto_id}, "sucesso": True, "mensagem": "Produto criado"}), 201


def atualizar_produto(produto_id):
    dados = request.get_json()

    produto_existente = produto_model.buscar_por_id(produto_id)
    if not produto_existente:
        raise AppError("Produto não encontrado", 404)

    if not dados:
        raise AppError("Dados inválidos", 400)

    erros = validators.validar_campos_obrigatorios_produto(dados)
    if erros:
        raise AppError(erros[0], 400)

    nome = dados["nome"]
    descricao = dados.get("descricao", "")
    preco = dados["preco"]
    estoque = dados["estoque"]
    categoria = dados.get("categoria", "geral")

    erros = validators.validar_preco_estoque(preco, estoque)
    if erros:
        raise AppError(erros[0], 400)

    produto_model.atualizar(produto_id, nome, descricao, preco, estoque, categoria)
    return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200


def deletar_produto(produto_id):
    produto = produto_model.buscar_por_id(produto_id)
    if not produto:
        raise AppError("Produto não encontrado", 404)

    produto_model.deletar(produto_id)
    logger.info("Produto %s deletado", produto_id)
    return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200


def buscar_produtos():
    termo = request.args.get("q", "")
    categoria = request.args.get("categoria", None)
    preco_min = request.args.get("preco_min", None)
    preco_max = request.args.get("preco_max", None)

    try:
        if preco_min:
            preco_min = float(preco_min)
        if preco_max:
            preco_max = float(preco_max)
    except ValueError:
        raise AppError("Parâmetro de preço inválido", 400)

    resultados = produto_model.buscar(termo, categoria, preco_min, preco_max)
    return jsonify({"dados": resultados, "total": len(resultados), "sucesso": True}), 200
