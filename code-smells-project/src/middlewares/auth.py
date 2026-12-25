from functools import wraps

from flask import g, request

from .errors import AppError
from ..constants import PAPEL_ADMIN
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


def _autenticar():
    usuario = obter_usuario_autenticado()
    if usuario is None:
        raise AppError("Autenticação obrigatória", 401, {"sucesso": False})
    g.usuario = usuario
    return usuario


def exigir_proprio_ou_admin_id(usuario_id):
    """Para rotas em que o dono do recurso só é conhecido dentro do controller."""
    if g.usuario["tipo"] != PAPEL_ADMIN and g.usuario["id"] != usuario_id:
        raise AppError("Acesso restrito ao próprio usuário ou a administradores", 403, {"sucesso": False})


def exigir_login(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        _autenticar()
        return view(*args, **kwargs)

    return wrapper


def exigir_proprio_ou_admin(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        _autenticar()
        exigir_proprio_ou_admin_id(kwargs["usuario_id"])
        return view(*args, **kwargs)

    return wrapper


def exigir_admin(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if _autenticar()["tipo"] != PAPEL_ADMIN:
            raise AppError("Acesso restrito a administradores", 403, {"sucesso": False})
        return view(*args, **kwargs)

    return wrapper
