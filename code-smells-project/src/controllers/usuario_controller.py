import logging

from flask import jsonify, request

from src.middlewares.error_handler import AppError
from src.models import usuario_model

logger = logging.getLogger(__name__)


def listar_usuarios():
    usuarios = usuario_model.listar_todos()
    return jsonify({"dados": usuarios, "sucesso": True}), 200


def buscar_usuario(usuario_id):
    usuario = usuario_model.buscar_por_id(usuario_id)
    if not usuario:
        raise AppError("Usuário não encontrado", 404)
    return jsonify({"dados": usuario, "sucesso": True}), 200


def criar_usuario():
    dados = request.get_json()
    if not dados:
        raise AppError("Dados inválidos", 400)

    nome = dados.get("nome", "")
    email = dados.get("email", "")
    senha = dados.get("senha", "")

    if not nome or not email or not senha:
        raise AppError("Nome, email e senha são obrigatórios", 400)

    usuario_id = usuario_model.criar(nome, email, senha)
    logger.info("Usuário criado: %s", email)
    return jsonify({"dados": {"id": usuario_id}, "sucesso": True}), 201


def login():
    dados = request.get_json()
    email = dados.get("email", "")
    senha = dados.get("senha", "")

    if not email or not senha:
        raise AppError("Email e senha são obrigatórios", 400)

    usuario = usuario_model.autenticar(email, senha)
    if usuario:
        logger.info("Login bem-sucedido: %s", email)
        return jsonify({"dados": usuario, "sucesso": True, "mensagem": "Login OK"}), 200

    logger.info("Login falhou: %s", email)
    raise AppError("Email ou senha inválidos", 401, {"sucesso": False})
