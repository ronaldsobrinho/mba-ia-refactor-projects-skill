import logging

from flask import request, jsonify
from sqlalchemy import func

from database import db
from middlewares.error_handler import AppError
from models.category import Category
from models.task import Task
from utils.helpers import DEFAULT_COLOR

logger = logging.getLogger(__name__)


def get_categories():
    categories = Category.query.all()
    task_counts = dict(db.session.query(Task.category_id, func.count()).group_by(Task.category_id).all())

    result = []
    for c in categories:
        cat_data = c.to_dict()
        cat_data['task_count'] = task_counts.get(c.id, 0)
        result.append(cat_data)
    return jsonify(result), 200


def create_category():
    data = request.get_json()
    if not data:
        raise AppError('Dados inválidos')

    name = data.get('name')
    if not name:
        raise AppError('Nome é obrigatório')

    category = Category()
    category.name = name
    category.description = data.get('description', '')
    category.color = data.get('color', DEFAULT_COLOR)

    db.session.add(category)
    db.session.commit()
    return jsonify(category.to_dict()), 201


def update_category(cat_id):
    cat = db.session.get(Category, cat_id)
    if not cat:
        raise AppError('Categoria não encontrada', 404)

    data = request.get_json()
    if not data:
        raise AppError('Dados inválidos')

    if 'name' in data:
        cat.name = data['name']
    if 'description' in data:
        cat.description = data['description']
    if 'color' in data:
        cat.color = data['color']

    db.session.commit()
    return jsonify(cat.to_dict()), 200


def delete_category(cat_id):
    cat = db.session.get(Category, cat_id)
    if not cat:
        raise AppError('Categoria não encontrada', 404)

    Task.query.filter_by(category_id=cat_id).update({'category_id': None})
    db.session.delete(cat)
    db.session.commit()
    return jsonify({'message': 'Categoria deletada'}), 200
