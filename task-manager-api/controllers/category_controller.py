from flask import jsonify

from controllers.request_body import read_json_object
from services import category_service, validators


def get_categories():
    return jsonify(category_service.list_categories()), 200


def create_category():
    fields = validators.new_category_fields(read_json_object())
    return jsonify(category_service.create_category(fields).to_dict()), 201


def update_category(cat_id):
    category = category_service.get_category(cat_id)
    changes = validators.category_changes(read_json_object())
    return jsonify(category_service.update_category(category, changes).to_dict()), 200


def delete_category(cat_id):
    category_service.delete_category(cat_id)
    return jsonify({'message': 'Categoria deletada'}), 200
