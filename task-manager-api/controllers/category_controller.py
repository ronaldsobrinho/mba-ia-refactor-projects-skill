from flask import request, jsonify
from database import db
from models.category import Category
from models.task import Task
from middlewares.error_handler import AppError
from utils.constants import DEFAULT_COLOR


def list_categories():
    task_counts = Task.counts_by_category()
    result = []
    for c in Category.query.all():
        cat_data = c.to_dict()
        cat_data['task_count'] = task_counts.get(c.id, 0)
        result.append(cat_data)
    return jsonify(result), 200


def create_category():
    data = request.get_json()
    if not data:
        raise AppError('Dados inválidos', 400)

    name = data.get('name')
    if not name:
        raise AppError('Nome é obrigatório', 400)

    category = Category()
    category.name = name
    category.description = data.get('description', '')
    category.color = data.get('color', DEFAULT_COLOR)

    try:
        db.session.add(category)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise AppError('Erro ao criar categoria', 500)

    return jsonify(category.to_dict()), 201


def update_category(cat_id):
    cat = db.session.get(Category, cat_id)
    if not cat:
        raise AppError('Categoria não encontrada', 404)

    data = request.get_json()
    if not data:
        raise AppError('Dados inválidos', 400)

    if 'name' in data:
        cat.name = data['name']
    if 'description' in data:
        cat.description = data['description']
    if 'color' in data:
        cat.color = data['color']

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise AppError('Erro ao atualizar', 500)

    return jsonify(cat.to_dict()), 200


def delete_category(cat_id):
    cat = db.session.get(Category, cat_id)
    if not cat:
        raise AppError('Categoria não encontrada', 404)

    try:
        Task.query.filter_by(category_id=cat_id).update({'category_id': None})
        db.session.delete(cat)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise AppError('Erro ao deletar', 500)

    return jsonify({'message': 'Categoria deletada'}), 200
