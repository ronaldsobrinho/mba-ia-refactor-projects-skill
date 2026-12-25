import logging

from sqlalchemy.exc import IntegrityError

from database import db, commit, delete_by_id
from middlewares.error_handler import AppError
from models.task import Task
from services import category_service, user_service
from services.notification_service import get_notification_service

logger = logging.getLogger(__name__)

TASK_NOT_FOUND = 'Task não encontrada'


def get_task(task_id):
    task = Task.find(task_id)
    if not task:
        raise AppError(TASK_NOT_FOUND, 404)
    return task


def list_tasks(owner_id):
    result = []
    for task in Task.list_by_owner(owner_id, with_relations=True):
        data = task.to_dict_with_overdue()
        data['user_name'] = task.user.name if task.user else None
        data['category_name'] = task.category.name if task.category else None
        result.append(data)
    return result


def search_tasks(owner_id, filters):
    return Task.search(owner_id, **filters)


def _check_references(fields):
    """Garante que usuário e categoria informados existem; devolve o responsável."""
    assignee = None
    if fields.get('user_id') is not None:
        assignee = user_service.get_user(fields['user_id'])
    if fields.get('category_id') is not None:
        category_service.get_category(fields['category_id'])
    return assignee


def _commit_task(fields):
    # O usuário ou a categoria podem ser excluídos entre a checagem e o commit.
    try:
        commit()
    except IntegrityError:
        _check_references(fields)
        raise


def create_task(fields):
    assignee = _check_references(fields)
    task = Task(**fields)
    db.session.add(task)
    _commit_task(fields)
    logger.info("Task criada: %s - %s", task.id, task.title)

    if assignee:
        get_notification_service().notify_task_assigned(assignee, task)
    return task


def update_task(task, changes):
    previous_user_id = task.user_id
    assignee = _check_references(changes)
    for field, value in changes.items():
        setattr(task, field, value)
    _commit_task(changes)
    logger.info("Task atualizada: %s", task.id)

    if assignee and assignee.id != previous_user_id:
        get_notification_service().notify_task_assigned(assignee, task)
    return task


def delete_task(task_id):
    if not delete_by_id(Task, get_task(task_id).id):
        raise AppError(TASK_NOT_FOUND, 404)
    commit()
    logger.info("Task deletada: %s", task_id)
