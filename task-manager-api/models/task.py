from sqlalchemy import func
from sqlalchemy.orm import joinedload

from database import db, find_by_id, utcnow
from utils.helpers import (
    CLOSED_STATUSES, DEFAULT_PRIORITY, MAX_TAGS_LENGTH, MAX_TITLE_LENGTH, STATUS_DONE, STATUS_PENDING, format_date,
)

SUMMARY_FIELDS = ('id', 'title', 'description', 'status', 'priority', 'created_at', 'due_date', 'overdue')


class Task(db.Model):
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(MAX_TITLE_LENGTH), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default=STATUS_PENDING)
    priority = db.Column(db.Integer, default=DEFAULT_PRIORITY)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow)
    due_date = db.Column(db.DateTime, nullable=True)
    tags = db.Column(db.String(MAX_TAGS_LENGTH), nullable=True)

    user = db.relationship('User', backref='tasks')
    category = db.relationship('Category', backref='tasks')

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'user_id': self.user_id,
            'category_id': self.category_id,
            'created_at': str(self.created_at),
            'updated_at': str(self.updated_at),
            'due_date': format_date(self.due_date),
            'tags': self.tags.split(',') if self.tags else [],
        }

    def to_dict_with_overdue(self):
        return {**self.to_dict(), 'overdue': self.is_overdue()}

    def to_summary_dict(self):
        data = self.to_dict_with_overdue()
        return {field: data[field] for field in SUMMARY_FIELDS}

    def is_overdue(self):
        if not self.due_date:
            return False
        return self.due_date < utcnow() and self.status not in CLOSED_STATUSES

    @classmethod
    def find(cls, task_id):
        return find_by_id(cls, task_id)

    @classmethod
    def list_by_owner(cls, owner_id=None, with_relations=False):
        """owner_id None traz as tasks de todos."""
        query = cls._owned_by(db.select(cls), owner_id)
        if with_relations:
            query = query.options(joinedload(cls.user), joinedload(cls.category))
        return db.session.scalars(query).all()

    @classmethod
    def search(cls, owner_id=None, text='', status='', priority=None, user_id=None):
        query = cls._owned_by(db.select(cls), owner_id)
        if text:
            query = query.where(db.or_(cls.title.like(f'%{text}%'), cls.description.like(f'%{text}%')))
        if status:
            query = query.where(cls.status == status)
        if priority is not None:
            query = query.where(cls.priority == priority)
        if user_id is not None:
            query = query.where(cls.user_id == user_id)
        return db.session.scalars(query).all()

    @classmethod
    def count_all(cls):
        return db.session.scalar(db.select(func.count()).select_from(cls))

    @classmethod
    def count_by_status(cls, owner_id=None):
        return cls._count_grouped(cls.status, cls._owned_by(db.select(cls.status, func.count()), owner_id))

    @classmethod
    def count_by_priority(cls):
        return cls._count_grouped(cls.priority)

    @classmethod
    def count_by_category(cls):
        return cls._count_grouped(cls.category_id)

    @classmethod
    def count_by_user(cls, status=None):
        query = db.select(cls.user_id, func.count())
        if status:
            query = query.where(cls.status == status)
        return cls._count_grouped(cls.user_id, query)

    @classmethod
    def count_created_since(cls, since):
        return db.session.scalar(db.select(func.count()).select_from(cls).where(cls.created_at >= since))

    @classmethod
    def count_completed_since(cls, since):
        query = db.select(func.count()).select_from(cls).where(cls.status == STATUS_DONE, cls.updated_at >= since)
        return db.session.scalar(query)

    @classmethod
    def unassign_category(cls, category_id):
        db.session.execute(db.update(cls).where(cls.category_id == category_id).values(category_id=None))

    @classmethod
    def delete_by_user(cls, user_id):
        db.session.execute(db.delete(cls).where(cls.user_id == user_id))

    @classmethod
    def _owned_by(cls, query, owner_id):
        return query if owner_id is None else query.where(cls.user_id == owner_id)

    @classmethod
    def _count_grouped(cls, column, query=None):
        if query is None:
            query = db.select(column, func.count())
        return dict(db.session.execute(query.group_by(column)).all())
