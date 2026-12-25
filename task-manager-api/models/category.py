from sqlalchemy import func

from database import db, find_by_id, utcnow
from utils.helpers import DEFAULT_COLOR, MAX_CATEGORY_DESCRIPTION_LENGTH, MAX_NAME_LENGTH


class Category(db.Model):
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(MAX_NAME_LENGTH), nullable=False)
    description = db.Column(db.String(MAX_CATEGORY_DESCRIPTION_LENGTH), nullable=True)
    color = db.Column(db.String(7), default=DEFAULT_COLOR)
    created_at = db.Column(db.DateTime, default=utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'color': self.color,
            'created_at': str(self.created_at),
        }

    @classmethod
    def find(cls, category_id):
        return find_by_id(cls, category_id)

    @classmethod
    def list_all(cls):
        return db.session.scalars(db.select(cls)).all()

    @classmethod
    def count_all(cls):
        return db.session.scalar(db.select(func.count()).select_from(cls))
