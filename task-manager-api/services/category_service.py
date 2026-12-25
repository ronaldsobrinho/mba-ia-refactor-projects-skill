from database import db, commit, delete_by_id
from middlewares.error_handler import AppError
from models.category import Category
from models.task import Task

CATEGORY_NOT_FOUND = 'Categoria não encontrada'


def get_category(category_id):
    category = Category.find(category_id)
    if not category:
        raise AppError(CATEGORY_NOT_FOUND, 404)
    return category


def list_categories():
    task_counts = Task.count_by_category()
    return [
        {**category.to_dict(), 'task_count': task_counts.get(category.id, 0)}
        for category in Category.list_all()
    ]


def create_category(fields):
    category = Category(**fields)
    db.session.add(category)
    commit()
    return category


def update_category(category, changes):
    for field, value in changes.items():
        setattr(category, field, value)
    commit()
    return category


def delete_category(category_id):
    category = get_category(category_id)
    Task.unassign_category(category.id)
    if not delete_by_id(Category, category.id):
        raise AppError(CATEGORY_NOT_FOUND, 404)
    commit()
