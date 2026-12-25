from flask import jsonify

from controllers.request_body import read_json_object
from middlewares.auth import get_current_user
from services import user_service, validators
from services.token_service import issue_token


def _caller_is_admin():
    caller = get_current_user()
    return bool(caller and caller.is_admin())


def get_users():
    return jsonify(user_service.list_users()), 200


def get_user(user_id):
    return jsonify(user_service.get_user_detail(user_id)), 200


def create_user():
    fields = validators.new_user_fields(read_json_object(), by_admin=_caller_is_admin())
    return jsonify(user_service.create_user(fields).to_dict()), 201


def update_user(user_id):
    user = user_service.get_user(user_id)
    changes = validators.user_changes(read_json_object(), by_admin=_caller_is_admin())
    return jsonify(user_service.update_user(user, changes).to_dict()), 200


def delete_user(user_id):
    user_service.delete_user(user_id)
    return jsonify({'message': 'Usuário deletado com sucesso'}), 200


def get_user_tasks(user_id):
    return jsonify(user_service.list_user_tasks(user_id)), 200


def login():
    email, password = validators.login_fields(read_json_object())
    user = user_service.authenticate(email, password)
    return jsonify({
        'message': 'Login realizado com sucesso',
        'user': user.to_dict(),
        'token': issue_token(user.id),
    }), 200
