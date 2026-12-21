import logging
import re
from flask import request, jsonify
from database import db
from models.user import User
from models.task import Task
from middlewares.error_handler import AppError
from utils.constants import VALID_ROLES, MIN_PASSWORD_LENGTH, EMAIL_PATTERN

logger = logging.getLogger(__name__)


def _validate_email_format(email):
    if not re.match(EMAIL_PATTERN, email):
        raise AppError('Email inválido', 400)


def _require_role(role):
    if role not in VALID_ROLES:
        raise AppError('Role inválido', 400)


def list_users():
    task_counts = Task.counts_by_user()
    result = []
    for u in User.query.all():
        user_data = u.to_dict()
        user_data['task_count'] = task_counts.get(u.id, 0)
        result.append(user_data)
    return jsonify(result), 200


def get_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        raise AppError('Usuário não encontrado', 404)

    data = user.to_dict()
    tasks = Task.query.filter_by(user_id=user_id).all()
    data['tasks'] = [t.to_dict() for t in tasks]
    return jsonify(data), 200


def create_user():
    data = request.get_json()
    if not data:
        raise AppError('Dados inválidos', 400)

    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    role = data.get('role', 'user')

    if not name:
        raise AppError('Nome é obrigatório', 400)
    if not email:
        raise AppError('Email é obrigatório', 400)
    if not password:
        raise AppError('Senha é obrigatória', 400)

    _validate_email_format(email)

    if len(password) < MIN_PASSWORD_LENGTH:
        raise AppError('Senha deve ter no mínimo 4 caracteres', 400)

    if User.query.filter_by(email=email).first():
        raise AppError('Email já cadastrado', 409)

    _require_role(role)

    user = User()
    user.name = name
    user.email = email
    user.set_password(password)
    user.role = role

    try:
        db.session.add(user)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise AppError('Erro ao criar usuário', 500)

    logger.info('Usuário criado: %s - %s', user.id, user.name)
    return jsonify(user.to_dict()), 201


def update_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        raise AppError('Usuário não encontrado', 404)

    data = request.get_json()
    if not data:
        raise AppError('Dados inválidos', 400)

    if 'name' in data:
        user.name = data['name']

    if 'email' in data:
        _validate_email_format(data['email'])
        existing = User.query.filter_by(email=data['email']).first()
        if existing and existing.id != user_id:
            raise AppError('Email já cadastrado', 409)
        user.email = data['email']

    if 'password' in data:
        if len(data['password']) < MIN_PASSWORD_LENGTH:
            raise AppError('Senha muito curta', 400)
        user.set_password(data['password'])

    if 'role' in data:
        _require_role(data['role'])
        user.role = data['role']

    if 'active' in data:
        user.active = data['active']

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise AppError('Erro ao atualizar', 500)

    return jsonify(user.to_dict()), 200


def delete_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        raise AppError('Usuário não encontrado', 404)

    try:
        Task.query.filter_by(user_id=user_id).delete()
        db.session.delete(user)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise AppError('Erro ao deletar', 500)

    logger.info('Usuário deletado: %s', user_id)
    return jsonify({'message': 'Usuário deletado com sucesso'}), 200


def get_user_tasks(user_id):
    user = db.session.get(User, user_id)
    if not user:
        raise AppError('Usuário não encontrado', 404)

    tasks = Task.query.filter_by(user_id=user_id).all()
    result = []
    for t in tasks:
        result.append({
            'id': t.id,
            'title': t.title,
            'description': t.description,
            'status': t.status,
            'priority': t.priority,
            'created_at': str(t.created_at),
            'due_date': str(t.due_date) if t.due_date else None,
            'overdue': t.is_overdue(),
        })
    return jsonify(result), 200


def login():
    data = request.get_json()
    if not data:
        raise AppError('Dados inválidos', 400)

    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        raise AppError('Email e senha são obrigatórios', 400)

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        raise AppError('Credenciais inválidas', 401)

    if not user.active:
        raise AppError('Usuário inativo', 403)

    return jsonify({
        'message': 'Login realizado com sucesso',
        'user': user.to_dict(),
        'token': 'fake-jwt-token-' + str(user.id),
    }), 200
