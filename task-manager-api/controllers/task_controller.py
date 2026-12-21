import logging
from datetime import datetime
from flask import request, jsonify
from database import db
from models.task import Task
from models.user import User
from models.category import Category
from middlewares.error_handler import AppError
from utils.time_utils import utcnow
from utils.constants import MIN_TITLE_LENGTH, MAX_TITLE_LENGTH, DEFAULT_PRIORITY

logger = logging.getLogger(__name__)


def _serialize_task(task, overdue=True, user_name=False, category_name=False):
    data = task.to_dict()
    if overdue:
        data['overdue'] = task.is_overdue()
    if user_name:
        data['user_name'] = task.user.name if task.user else None
    if category_name:
        data['category_name'] = task.category.name if task.category else None
    return data


def list_tasks():
    tasks = Task.list_with_relations()
    result = [_serialize_task(t, overdue=True, user_name=True, category_name=True) for t in tasks]
    return jsonify(result), 200


def get_task(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        raise AppError('Task não encontrada', 404)
    return jsonify(_serialize_task(task)), 200


def _validate_title(title):
    if len(title) < MIN_TITLE_LENGTH:
        raise AppError('Título muito curto', 400)
    if len(title) > MAX_TITLE_LENGTH:
        raise AppError('Título muito longo', 400)


def _validate_status(status):
    if not Task.validate_status(status):
        raise AppError('Status inválido', 400)


def _validate_priority(priority):
    try:
        p = int(priority)
    except (TypeError, ValueError):
        raise AppError('Prioridade deve ser entre 1 e 5', 400)
    if not Task.validate_priority(p):
        raise AppError('Prioridade deve ser entre 1 e 5', 400)
    return p


def _require_user(user_id):
    if user_id and not db.session.get(User, user_id):
        raise AppError('Usuário não encontrado', 404)


def _require_category(category_id):
    if category_id and not db.session.get(Category, category_id):
        raise AppError('Categoria não encontrada', 404)


def _normalize_tags(tags):
    if isinstance(tags, list):
        return ','.join(tags)
    return tags


def create_task():
    data = request.get_json()
    if not data:
        raise AppError('Dados inválidos', 400)

    title = data.get('title')
    if not title:
        raise AppError('Título é obrigatório', 400)
    _validate_title(title)

    status = data.get('status', 'pending')
    _validate_status(status)

    priority = _validate_priority(data.get('priority', DEFAULT_PRIORITY))

    user_id = data.get('user_id')
    category_id = data.get('category_id')
    _require_user(user_id)
    _require_category(category_id)

    task = Task()
    task.title = title
    task.description = data.get('description', '')
    task.status = status
    task.priority = priority
    task.user_id = user_id
    task.category_id = category_id

    due_date = data.get('due_date')
    if due_date:
        try:
            task.due_date = datetime.strptime(due_date, '%Y-%m-%d')
        except ValueError:
            raise AppError('Formato de data inválido. Use YYYY-MM-DD', 400)

    tags = data.get('tags')
    if tags:
        task.tags = _normalize_tags(tags)

    try:
        db.session.add(task)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise AppError('Erro ao criar task', 500)

    logger.info('Task criada: %s - %s', task.id, task.title)
    return jsonify(task.to_dict()), 201


def update_task(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        raise AppError('Task não encontrada', 404)

    data = request.get_json()
    if not data:
        raise AppError('Dados inválidos', 400)

    if 'title' in data:
        _validate_title(data['title'])
        task.title = data['title']

    if 'description' in data:
        task.description = data['description']

    if 'status' in data:
        _validate_status(data['status'])
        task.status = data['status']

    if 'priority' in data:
        task.priority = _validate_priority(data['priority'])

    if 'user_id' in data:
        _require_user(data['user_id'])
        task.user_id = data['user_id']

    if 'category_id' in data:
        _require_category(data['category_id'])
        task.category_id = data['category_id']

    if 'due_date' in data:
        if data['due_date']:
            try:
                task.due_date = datetime.strptime(data['due_date'], '%Y-%m-%d')
            except ValueError:
                raise AppError('Formato de data inválido', 400)
        else:
            task.due_date = None

    if 'tags' in data:
        task.tags = _normalize_tags(data['tags'])

    task.updated_at = utcnow()

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise AppError('Erro ao atualizar', 500)

    logger.info('Task atualizada: %s', task.id)
    return jsonify(task.to_dict()), 200


def delete_task(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        raise AppError('Task não encontrada', 404)

    try:
        db.session.delete(task)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise AppError('Erro ao deletar', 500)

    logger.info('Task deletada: %s', task_id)
    return jsonify({'message': 'Task deletada com sucesso'}), 200


def search_tasks():
    query = request.args.get('q', '')
    status = request.args.get('status', '')
    priority_raw = request.args.get('priority', '')
    user_id_raw = request.args.get('user_id', '')

    priority = None
    if priority_raw:
        try:
            priority = int(priority_raw)
        except ValueError:
            raise AppError('Prioridade inválida', 400)

    user_id = None
    if user_id_raw:
        try:
            user_id = int(user_id_raw)
        except ValueError:
            raise AppError('ID de usuário inválido', 400)

    tasks = Task.search(query=query, status=status, priority=priority, user_id=user_id)
    return jsonify([t.to_dict() for t in tasks]), 200


def task_stats():
    status_counts = Task.counts_by_status()
    total = sum(status_counts.values())
    overdue_count = sum(1 for t in Task.query.all() if t.is_overdue())

    done = status_counts.get('done', 0)
    stats = {
        'total': total,
        'pending': status_counts.get('pending', 0),
        'in_progress': status_counts.get('in_progress', 0),
        'done': done,
        'cancelled': status_counts.get('cancelled', 0),
        'overdue': overdue_count,
        'completion_rate': round((done / total) * 100, 2) if total > 0 else 0,
    }
    return jsonify(stats), 200
