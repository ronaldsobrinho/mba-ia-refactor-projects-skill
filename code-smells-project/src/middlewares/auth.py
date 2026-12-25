from functools import wraps

from flask import request

from .errors import AppError
from ..models import usuario_model
from ..services import token_service


def obter_usuario_autenticado():
    scheme, _, token = request.headers.get("Authorization", "").partition(" ")
    if scheme != "Bearer" or not token:
        return None
    usuario_id = token_service.ler(token)
    if usuario_id is None:
        return None
    return usuario_model.buscar_por_id(usuario_id)


def exigir_admin(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        usuario = obter_usuario_autenticado()
        if usuario is None:
            raise AppError("Autenticação obrigatória", 401, {"sucesso": False})
        if usuario["tipo"] != "admin":
            raise AppError("Acesso restrito a administradores", 403, {"sucesso": False})
        return view(*args, **kwargs)

    return wrapper
