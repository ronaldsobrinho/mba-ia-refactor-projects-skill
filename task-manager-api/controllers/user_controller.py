import logging

from flask import request, jsonify
from sqlalchemy import func

from database import db
from middlewares.auth import get_current_user
from middlewares.error_handler import AppError
from models.task import Task
from models.user import User
from services.token_service import issue_token
from utils.helpers import VALID_ROLES, MIN_PASSWORD_LENGTH, validate_email

logger = logging.getLogger(__name__)


def get_users():
    users = User.query.all()
    task_counts = dict(db.session.query(Task.user_id, func.count()).group_by(Task.user_id).all())

    result = []
    for u in users:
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
        raise AppError('Dados inválidos')

    name = data.get('name')
    email = data.get('email')
    password = data.get('password')

    if not name:
        raise AppError('Nome é obrigatório')
    if not email:
        raise AppError('Email é obrigatório')
    if not password:
        raise AppError('Senha é obrigatória')
    if not isinstance(password, str):
        raise AppError('Senha inválida')
    if not validate_email(email):
        raise AppError('Email inválido')
    if len(password) < MIN_PASSWORD_LENGTH:
        raise AppError(f'Senha deve ter no mínimo {MIN_PASSWORD_LENGTH} caracteres')

    existing = User.query.filter_by(email=email).first()
    if existing:
        raise AppError('Email já cadastrado', 409)

    caller = get_current_user()
    role = 'user'
    if caller and caller.is_admin():
        requested_role = data.get('role', 'user')
        if requested_role not in VALID_ROLES:
            raise AppError('Role inválido')
        role = requested_role

    user = User()
    user.name = name
    user.email = email
    user.set_password(password)
    user.role = role

    db.session.add(user)
    db.session.commit()
    logger.info("Usuário criado: %s - %s", user.id, user.name)

    return jsonify(user.to_dict()), 201


def update_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        raise AppError('Usuário não encontrado', 404)

    data = request.get_json()
    if not data:
        raise AppError('Dados inválidos')

    if 'name' in data:
        user.name = data['name']

    if 'email' in data:
        if not validate_email(data['email']):
            raise AppError('Email inválido')
        existing = User.query.filter_by(email=data['email']).first()
        if existing and existing.id != user_id:
            raise AppError('Email já cadastrado', 409)
        user.email = data['email']

    if 'password' in data:
        if not isinstance(data['password'], str):
            raise AppError('Senha inválida')
        if len(data['password']) < MIN_PASSWORD_LENGTH:
            raise AppError('Senha muito curta')
        user.set_password(data['password'])

    caller = get_current_user()
    if caller and caller.is_admin():
        if 'role' in data:
            if data['role'] not in VALID_ROLES:
                raise AppError('Role inválido')
            user.role = data['role']
        if 'active' in data:
            user.active = data['active']

    db.session.commit()
    return jsonify(user.to_dict()), 200


def delete_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        raise AppError('Usuário não encontrado', 404)

    tasks = Task.query.filter_by(user_id=user_id).all()
    for t in tasks:
        db.session.delete(t)

    db.session.delete(user)
    db.session.commit()
    logger.info("Usuário deletado: %s", user_id)
    return jsonify({'message': 'Usuário deletado com sucesso'}), 200


def get_user_tasks(user_id):
    user = db.session.get(User, user_id)
    if not user:
        raise AppError('Usuário não encontrado', 404)

    tasks = Task.query.filter_by(user_id=user_id).all()
    result = []
    for t in tasks:
        task_data = {
            'id': t.id,
            'title': t.title,
            'description': t.description,
            'status': t.status,
            'priority': t.priority,
            'created_at': str(t.created_at),
            'due_date': str(t.due_date) if t.due_date else None,
            'overdue': t.is_overdue(),
        }
        result.append(task_data)

    return jsonify(result), 200


def login():
    data = request.get_json()
    if not data:
        raise AppError('Dados inválidos')

    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        raise AppError('Email e senha são obrigatórios')
    if not isinstance(password, str):
        raise AppError('Credenciais inválidas', 401)

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        raise AppError('Credenciais inválidas', 401)

    if not user.active:
        raise AppError('Usuário inativo', 403)

    return jsonify({
        'message': 'Login realizado com sucesso',
        'user': user.to_dict(),
        'token': issue_token(user.id),
    }), 200
