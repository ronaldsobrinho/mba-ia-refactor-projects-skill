import logging

from sqlalchemy.exc import IntegrityError

from database import db, commit, delete_by_id
from middlewares.error_handler import AppError
from models.task import Task
from models.user import User

logger = logging.getLogger(__name__)

EMAIL_TAKEN = 'Email já cadastrado'
USER_NOT_FOUND = 'Usuário não encontrado'


def get_user(user_id):
    user = User.find(user_id)
    if not user:
        raise AppError(USER_NOT_FOUND, 404)
    return user


def list_users():
    task_counts = Task.count_by_user()
    return [{**user.to_dict(), 'task_count': task_counts.get(user.id, 0)} for user in User.list_all()]


def get_user_detail(user_id):
    user = get_user(user_id)
    return {**user.to_dict(), 'tasks': [task.to_dict() for task in Task.list_by_owner(user.id)]}


def list_user_tasks(user_id):
    user = get_user(user_id)
    return [task.to_summary_dict() for task in Task.list_by_owner(user.id)]


def _ensure_email_free(email, user_id=None):
    existing = User.find_by_email(email)
    if existing and existing.id != user_id:
        raise AppError(EMAIL_TAKEN, 409)


def _commit_user():
    # Outra requisição pode gravar o mesmo e-mail entre a checagem e o commit.
    try:
        commit()
    except IntegrityError:
        raise AppError(EMAIL_TAKEN, 409)


def create_user(fields):
    password = fields.pop('password')
    _ensure_email_free(fields['email'])
    user = User(**fields)
    user.set_password(password)
    db.session.add(user)
    _commit_user()
    logger.info("Usuário criado: %s", user.id)
    return user


def update_user(user, changes):
    password = changes.pop('password', None)
    if 'email' in changes:
        _ensure_email_free(changes['email'], user.id)
    for field, value in changes.items():
        setattr(user, field, value)
    if password is not None:
        user.set_password(password)
    _commit_user()
    return user


def delete_user(user_id):
    user = get_user(user_id)
    Task.delete_by_user(user.id)
    if not delete_by_id(User, user.id):
        raise AppError(USER_NOT_FOUND, 404)
    commit()
    logger.info("Usuário deletado: %s", user_id)


def authenticate(email, password):
    user = User.find_by_email(email)
    if not user or not user.check_password(password):
        raise AppError('Credenciais inválidas', 401)
    if not user.active:
        raise AppError('Usuário inativo', 403)
    return user
