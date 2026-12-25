from functools import wraps

from flask import g, request

from middlewares.error_handler import AppError
from models.user import User
from services.token_service import read_token


def get_current_user():
    scheme, _, token = request.headers.get('Authorization', '').partition(' ')
    if scheme != 'Bearer' or not token:
        return None
    user_id = read_token(token)
    if user_id is None:
        return None
    user = User.find(user_id)
    if user is None or not user.active:
        return None
    return user


def _authenticate():
    user = get_current_user()
    if user is None:
        raise AppError('Autenticação obrigatória', 401)
    g.user = user
    return user


def check_self_or_admin(owner_id):
    """Para rotas em que o dono do recurso só é conhecido dentro do controller."""
    if not g.user.is_admin() and g.user.id != owner_id:
        raise AppError('Acesso restrito ao próprio usuário ou a administradores', 403)


def require_login(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        _authenticate()
        return view(*args, **kwargs)
    return wrapper


def require_admin(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not _authenticate().is_admin():
            raise AppError('Acesso restrito a administradores', 403)
        return view(*args, **kwargs)
    return wrapper


def require_self_or_admin(id_param):
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            _authenticate()
            check_self_or_admin(kwargs.get(id_param))
            return view(*args, **kwargs)
        return wrapper
    return decorator
