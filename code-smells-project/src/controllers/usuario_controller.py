from flask import jsonify, request

from ..middlewares.errors import AppError
from ..models import usuario_model
from ..services import token_service
from ..utils.validators import validar_login, validar_novo_usuario


def listar():
    usuarios = usuario_model.listar_todos()
    return jsonify({"dados": usuarios, "sucesso": True}), 200


def buscar(usuario_id):
    usuario = usuario_model.buscar_por_id(usuario_id)
    if not usuario:
        raise AppError("Usuário não encontrado", 404)
    return jsonify({"dados": usuario, "sucesso": True}), 200


def criar():
    novo_usuario = validar_novo_usuario(request.get_json(silent=True))
    try:
        usuario_id = usuario_model.criar(**novo_usuario)
    except usuario_model.EmailJaCadastradoError as err:
        raise AppError(str(err), 400)
    return jsonify({"dados": {"id": usuario_id}, "sucesso": True}), 201


def login():
    email, senha = validar_login(request.get_json(silent=True))

    usuario = usuario_model.autenticar(email, senha)
    if not usuario:
        raise AppError("Email ou senha inválidos", 401, {"sucesso": False})

    token = token_service.emitir(usuario["id"])
    return jsonify({
        "dados": {**usuario, "token": token},
        "sucesso": True,
        "mensagem": "Login OK",
    }), 200
