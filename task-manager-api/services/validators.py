"""Regras de validação das entradas; cada campo é validado em um único lugar."""
from datetime import datetime

from database import MAX_DB_INTEGER, MAX_SEARCH_BYTES
from middlewares.error_handler import AppError
from utils.helpers import (
    COLOR_PATTERN, DEFAULT_COLOR, DEFAULT_PRIORITY, DUE_DATE_FORMAT, MAX_CATEGORY_DESCRIPTION_LENGTH,
    MAX_EMAIL_LENGTH, MAX_NAME_LENGTH, MAX_PRIORITY, MAX_TAGS_LENGTH, MAX_TITLE_LENGTH, MIN_PASSWORD_LENGTH,
    MIN_PRIORITY, MIN_TITLE_LENGTH, STATUS_PENDING, VALID_ROLES, VALID_STATUSES, validate_email,
)

INVALID_BODY = 'Dados inválidos'


def require_object(data):
    if not isinstance(data, dict) or not data:
        raise AppError(INVALID_BODY)
    return data


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _is_missing(value):
    return value is None or value == ''


def _text(value, message):
    if not isinstance(value, str):
        raise AppError(message)
    try:
        value.encode('utf-8')
    except UnicodeEncodeError:
        raise AppError(message)
    return value


def _limited(value, max_length, message):
    if len(value) > max_length:
        raise AppError(message)
    return value


def _required_text(value, missing_message, invalid_message):
    if _is_missing(value):
        raise AppError(missing_message)
    if not _text(value, invalid_message).strip():
        raise AppError(missing_message)
    return value


def _title(value):
    title = _required_text(value, 'Título é obrigatório', 'Título inválido')
    if len(title) < MIN_TITLE_LENGTH:
        raise AppError('Título muito curto')
    return _limited(title, MAX_TITLE_LENGTH, 'Título muito longo')


def _status(value):
    if value not in VALID_STATUSES:
        raise AppError('Status inválido')
    return value


def _priority(value):
    if not _is_int(value):
        raise AppError('Prioridade inválida')
    if not MIN_PRIORITY <= value <= MAX_PRIORITY:
        raise AppError(f'Prioridade deve ser entre {MIN_PRIORITY} e {MAX_PRIORITY}')
    return value


def _reference(message):
    def rule(value):
        if value is not None and not (_is_int(value) and abs(value) <= MAX_DB_INTEGER):
            raise AppError(message)
        return value
    return rule


def _due_date(value):
    if _is_missing(value):
        return None
    try:
        return datetime.strptime(value, DUE_DATE_FORMAT)
    except (TypeError, ValueError):
        raise AppError('Formato de data inválido. Use YYYY-MM-DD')


def _description(value):
    return _text(value, 'Descrição inválida')


def _category_description(value):
    return _limited(_description(value), MAX_CATEGORY_DESCRIPTION_LENGTH, 'Descrição muito longa')


def _tags(value):
    if value is None:
        return None
    if isinstance(value, list):
        tags = ','.join(_text(tag, 'Tags inválidas') for tag in value)
    else:
        tags = _text(value, 'Tags inválidas')
    return _limited(tags, MAX_TAGS_LENGTH, 'Tags muito longas')


def _name(value):
    name = _required_text(value, 'Nome é obrigatório', 'Nome inválido')
    return _limited(name, MAX_NAME_LENGTH, 'Nome muito longo')


def _color(value):
    if not COLOR_PATTERN.fullmatch(_text(value, 'Cor inválida')):
        raise AppError('Cor inválida')
    return value


def _email(value):
    email = _limited(_text(value, 'Email inválido'), MAX_EMAIL_LENGTH, 'Email muito longo')
    if not validate_email(email):
        raise AppError('Email inválido')
    return email


def _password(short_message):
    def rule(value):
        if len(_text(value, 'Senha inválida')) < MIN_PASSWORD_LENGTH:
            raise AppError(short_message)
        return value
    return rule


def _role(value):
    if value not in VALID_ROLES:
        raise AppError('Role inválido')
    return value


def _active(value):
    if not isinstance(value, bool):
        raise AppError('Campo active inválido')
    return value


def _apply(rules, data):
    return {field: rule(data[field]) for field, rule in rules.items() if field in data}


TASK_RULES = {
    'title': _title,
    'status': _status,
    'priority': _priority,
    'user_id': _reference('user_id inválido'),
    'category_id': _reference('category_id inválido'),
    'due_date': _due_date,
    'description': _description,
    'tags': _tags,
}
TASK_DEFAULTS = {
    'title': None, 'status': STATUS_PENDING, 'priority': DEFAULT_PRIORITY, 'user_id': None,
    'category_id': None, 'due_date': None, 'description': '', 'tags': None,
}

CATEGORY_RULES = {'name': _name, 'description': _category_description, 'color': _color}
CATEGORY_DEFAULTS = {'name': None, 'description': '', 'color': DEFAULT_COLOR}


def new_task_fields(data):
    return _apply(TASK_RULES, {**TASK_DEFAULTS, **data})


def task_changes(data):
    return _apply(TASK_RULES, data)


def new_category_fields(data):
    return _apply(CATEGORY_RULES, {**CATEGORY_DEFAULTS, **data})


def category_changes(data):
    return _apply(CATEGORY_RULES, data)


def new_user_fields(data, by_admin):
    """`role` só é lido quando quem cria é admin; dos demais é ignorado."""
    name = _name(data.get('name'))
    if _is_missing(data.get('email')):
        raise AppError('Email é obrigatório')
    if _is_missing(data.get('password')):
        raise AppError('Senha é obrigatória')
    fields = {
        'name': name,
        'password': _password(f'Senha deve ter no mínimo {MIN_PASSWORD_LENGTH} caracteres')(data['password']),
        'email': _email(data['email']),
    }
    if by_admin and 'role' in data:
        fields['role'] = _role(data['role'])
    return fields


def user_changes(data, by_admin):
    """`role` e `active` só são lidos quando quem altera é admin."""
    rules = {'name': _name, 'email': _email, 'password': _password('Senha muito curta')}
    if by_admin:
        rules.update(role=_role, active=_active)
    return _apply(rules, data)


def login_fields(data):
    email, password = data.get('email'), data.get('password')
    if _is_missing(email) or _is_missing(password):
        raise AppError('Email e senha são obrigatórios')
    return _text(email, 'Email inválido'), _text(password, 'Senha inválida')


def _query_int(value, message):
    if not value:
        return None
    try:
        number = int(value)
    except ValueError:
        raise AppError(message)
    if abs(number) > MAX_DB_INTEGER:
        raise AppError(message)
    return number


def _search_text(value):
    if len(value.encode('utf-8')) > MAX_SEARCH_BYTES:
        raise AppError('Busca muito longa')
    return value


def search_filters(args):
    return {
        'text': _search_text(args.get('q', '')),
        'status': args.get('status', ''),
        'priority': _query_int(args.get('priority', ''), 'Prioridade inválida'),
        'user_id': _query_int(args.get('user_id', ''), 'user_id inválido'),
    }
