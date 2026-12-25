from flask import g, request, jsonify

from controllers.request_body import read_json_object
from middlewares.auth import check_self_or_admin
from services import report_service, task_service, validators


def _visible_owner_id():
    """Admin enxerga todas as tasks (None); os demais, só as próprias."""
    return None if g.user.is_admin() else g.user.id


def get_tasks():
    return jsonify(task_service.list_tasks(_visible_owner_id())), 200


def get_task(task_id):
    task = task_service.get_task(task_id)
    check_self_or_admin(task.user_id)
    return jsonify(task.to_dict_with_overdue()), 200


def create_task():
    fields = validators.new_task_fields(read_json_object())
    if not g.user.is_admin():
        fields['user_id'] = fields['user_id'] or g.user.id
        check_self_or_admin(fields['user_id'])
    return jsonify(task_service.create_task(fields).to_dict()), 201


def update_task(task_id):
    task = task_service.get_task(task_id)
    check_self_or_admin(task.user_id)
    changes = validators.task_changes(read_json_object())
    if 'user_id' in changes:
        check_self_or_admin(changes['user_id'])
    return jsonify(task_service.update_task(task, changes).to_dict()), 200


def delete_task(task_id):
    task_service.delete_task(task_id)
    return jsonify({'message': 'Task deletada com sucesso'}), 200


def search_tasks():
    filters = validators.search_filters(request.args)
    tasks = task_service.search_tasks(_visible_owner_id(), filters)
    return jsonify([task.to_dict() for task in tasks]), 200


def task_stats():
    return jsonify(report_service.task_stats(_visible_owner_id())), 200
