from functools import wraps

from flask import request

from database import db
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
    return db.session.get(User, user_id)


def require_admin(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        user = get_current_user()
        if user is None:
            raise AppError('Autenticação obrigatória', 401)
        if not user.is_admin():
            raise AppError('Acesso restrito a administradores', 403)
        return view(*args, **kwargs)
    return wrapper


def require_self_or_admin(id_param):
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            user = get_current_user()
            if user is None:
                raise AppError('Autenticação obrigatória', 401)
            if not user.is_admin() and user.id != kwargs.get(id_param):
                raise AppError('Acesso restrito ao próprio usuário ou a administradores', 403)
            return view(*args, **kwargs)
        return wrapper
    return decorator
