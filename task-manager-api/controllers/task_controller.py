import logging
from datetime import datetime

from flask import g, request, jsonify
from sqlalchemy import func
from sqlalchemy.orm import joinedload

from database import db
from middlewares.auth import check_self_or_admin
from middlewares.error_handler import AppError
from models.task import Task
from models.user import User
from models.category import Category
from services.notification_service import get_notification_service
from utils.helpers import VALID_STATUSES, MIN_TITLE_LENGTH, MAX_TITLE_LENGTH

logger = logging.getLogger(__name__)

DUE_DATE_FORMAT = '%Y-%m-%d'


def _validate_title(title):
    if not title:
        raise AppError('Título é obrigatório')
    if len(title) < MIN_TITLE_LENGTH:
        raise AppError('Título muito curto')
    if len(title) > MAX_TITLE_LENGTH:
        raise AppError('Título muito longo')


def _validate_status(status):
    if status not in VALID_STATUSES:
        raise AppError('Status inválido')


def _validate_priority(priority):
    if not isinstance(priority, int):
        raise AppError('Prioridade inválida')
    if priority < 1 or priority > 5:
        raise AppError('Prioridade deve ser entre 1 e 5')


def _parse_due_date(value):
    try:
        return datetime.strptime(value, DUE_DATE_FORMAT)
    except (TypeError, ValueError):
        raise AppError('Formato de data inválido. Use YYYY-MM-DD')


def _serialize_tags(tags):
    return ','.join(tags) if isinstance(tags, list) else tags


def _visible_tasks():
    """Admin enxerga todas as tasks; os demais, só as próprias."""
    if g.user.is_admin():
        return Task.query
    return Task.query.filter(Task.user_id == g.user.id)


def get_tasks():
    tasks = _visible_tasks().options(joinedload(Task.user), joinedload(Task.category)).all()
    result = []
    for t in tasks:
        task_data = t.to_dict()
        task_data['overdue'] = t.is_overdue()
        task_data['user_name'] = t.user.name if t.user else None
        task_data['category_name'] = t.category.name if t.category else None
        result.append(task_data)
    return jsonify(result), 200


def get_task(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        raise AppError('Task não encontrada', 404)
    check_self_or_admin(task.user_id)
    return jsonify({**task.to_dict(), 'overdue': task.is_overdue()}), 200


def create_task():
    data = request.get_json()
    if not data:
        raise AppError('Dados inválidos')

    title = data.get('title')
    _validate_title(title)

    status = data.get('status', 'pending')
    _validate_status(status)

    priority = data.get('priority', 3)
    _validate_priority(priority)

    user_id = data.get('user_id')
    if not g.user.is_admin():
        user_id = user_id or g.user.id
        check_self_or_admin(user_id)
    user = None
    if user_id:
        user = db.session.get(User, user_id)
        if not user:
            raise AppError('Usuário não encontrado', 404)

    category_id = data.get('category_id')
    if category_id and not db.session.get(Category, category_id):
        raise AppError('Categoria não encontrada', 404)

    task = Task()
    task.title = title
    task.description = data.get('description', '')
    task.status = status
    task.priority = priority
    task.user_id = user_id
    task.category_id = category_id

    due_date = data.get('due_date')
    if due_date:
        task.due_date = _parse_due_date(due_date)

    tags = data.get('tags')
    if tags:
        task.tags = _serialize_tags(tags)

    db.session.add(task)
    db.session.commit()
    logger.info("Task criada: %s - %s", task.id, task.title)

    if user:
        get_notification_service().notify_task_assigned(user, task)

    return jsonify(task.to_dict()), 201


def update_task(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        raise AppError('Task não encontrada', 404)
    check_self_or_admin(task.user_id)

    data = request.get_json()
    if not data:
        raise AppError('Dados inválidos')

    if 'title' in data:
        if len(data['title']) < MIN_TITLE_LENGTH:
            raise AppError('Título muito curto')
        if len(data['title']) > MAX_TITLE_LENGTH:
            raise AppError('Título muito longo')
        task.title = data['title']

    if 'description' in data:
        task.description = data['description']

    if 'status' in data:
        _validate_status(data['status'])
        task.status = data['status']

    if 'priority' in data:
        _validate_priority(data['priority'])
        task.priority = data['priority']

    if 'user_id' in data:
        check_self_or_admin(data['user_id'])
        if data['user_id'] and not db.session.get(User, data['user_id']):
            raise AppError('Usuário não encontrado', 404)
        task.user_id = data['user_id']

    if 'category_id' in data:
        if data['category_id'] and not db.session.get(Category, data['category_id']):
            raise AppError('Categoria não encontrada', 404)
        task.category_id = data['category_id']

    if 'due_date' in data:
        task.due_date = _parse_due_date(data['due_date']) if data['due_date'] else None

    if 'tags' in data:
        task.tags = _serialize_tags(data['tags'])

    db.session.commit()
    logger.info("Task atualizada: %s", task.id)
    return jsonify(task.to_dict()), 200


def delete_task(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        raise AppError('Task não encontrada', 404)

    db.session.delete(task)
    db.session.commit()
    logger.info("Task deletada: %s", task_id)
    return jsonify({'message': 'Task deletada com sucesso'}), 200


def search_tasks():
    query = request.args.get('q', '')
    status = request.args.get('status', '')
    priority = request.args.get('priority', '')
    user_id = request.args.get('user_id', '')

    tasks = _visible_tasks()

    if query:
        tasks = tasks.filter(
            db.or_(
                Task.title.like(f'%{query}%'),
                Task.description.like(f'%{query}%')
            )
        )

    if status:
        tasks = tasks.filter(Task.status == status)

    if priority:
        try:
            tasks = tasks.filter(Task.priority == int(priority))
        except ValueError:
            raise AppError('Prioridade inválida')

    if user_id:
        try:
            tasks = tasks.filter(Task.user_id == int(user_id))
        except ValueError:
            raise AppError('user_id inválido')

    return jsonify([t.to_dict() for t in tasks.all()]), 200


def task_stats():
    status_query = db.session.query(Task.status, func.count())
    if not g.user.is_admin():
        status_query = status_query.filter(Task.user_id == g.user.id)
    counts = dict(status_query.group_by(Task.status).all())
    total = sum(counts.values())

    overdue_count = sum(1 for t in _visible_tasks().all() if t.is_overdue())

    stats = {
        'total': total,
        'pending': counts.get('pending', 0),
        'in_progress': counts.get('in_progress', 0),
        'done': counts.get('done', 0),
        'cancelled': counts.get('cancelled', 0),
        'overdue': overdue_count,
        'completion_rate': round((counts.get('done', 0) / total) * 100, 2) if total > 0 else 0,
    }

    return jsonify(stats), 200
