from flask import jsonify, request

from ..middlewares.errors import AppError
from ..models import usuario_model
from ..services import token_service


def listar():
    usuarios = usuario_model.listar_todos()
    return jsonify({"dados": usuarios, "sucesso": True}), 200


def buscar(usuario_id):
    usuario = usuario_model.buscar_por_id(usuario_id)
    if not usuario:
        raise AppError("Usuário não encontrado", 404)
    return jsonify({"dados": usuario, "sucesso": True}), 200


def criar():
    dados = request.get_json(silent=True)
    if not dados:
        raise AppError("Dados inválidos")

    nome = dados.get("nome", "")
    email = dados.get("email", "")
    senha = dados.get("senha", "")

    if not nome or not email or not senha:
        raise AppError("Nome, email e senha são obrigatórios")
    if not isinstance(senha, str):
        raise AppError("Senha deve ser texto")

    usuario_id = usuario_model.criar(nome, email, senha)
    return jsonify({"dados": {"id": usuario_id}, "sucesso": True}), 201


def login():
    dados = request.get_json(silent=True) or {}
    email = dados.get("email", "")
    senha = dados.get("senha", "")

    if not email or not senha:
        raise AppError("Email e senha são obrigatórios")
    if not isinstance(senha, str):
        raise AppError("Senha deve ser texto")

    usuario = usuario_model.autenticar(email, senha)
    if not usuario:
        raise AppError("Email ou senha inválidos", 401, {"sucesso": False})

    token = token_service.emitir(usuario["id"])
    return jsonify({
        "dados": {**usuario, "token": token},
        "sucesso": True,
        "mensagem": "Login OK",
    }), 200
