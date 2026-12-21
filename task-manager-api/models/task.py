from sqlalchemy.orm import joinedload
from database import db
from utils.time_utils import utcnow
from utils.constants import VALID_STATUSES, MIN_PRIORITY, MAX_PRIORITY


class Task(db.Model):
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default='pending')
    priority = db.Column(db.Integer, default=3)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow)
    due_date = db.Column(db.DateTime, nullable=True)
    tags = db.Column(db.String(500), nullable=True)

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
            'due_date': str(self.due_date) if self.due_date else None,
            'tags': self.tags.split(',') if self.tags else [],
        }

    @staticmethod
    def validate_status(new_status):
        return new_status in VALID_STATUSES

    @staticmethod
    def validate_priority(p):
        return MIN_PRIORITY <= p <= MAX_PRIORITY

    def is_overdue(self):
        return bool(self.due_date) and self.due_date < utcnow() and self.status not in ('done', 'cancelled')

    @classmethod
    def list_with_relations(cls):
        """Todas as tasks com user/category já carregados, sem N+1."""
        return cls.query.options(joinedload(cls.user), joinedload(cls.category)).all()

    @classmethod
    def search(cls, query=None, status=None, priority=None, user_id=None):
        tasks = cls.query
        if query:
            tasks = tasks.filter(db.or_(cls.title.like(f'%{query}%'), cls.description.like(f'%{query}%')))
        if status:
            tasks = tasks.filter(cls.status == status)
        if priority is not None:
            tasks = tasks.filter(cls.priority == priority)
        if user_id is not None:
            tasks = tasks.filter(cls.user_id == user_id)
        return tasks.all()

    @classmethod
    def counts_by_status(cls):
        rows = db.session.query(cls.status, db.func.count()).group_by(cls.status).all()
        return dict(rows)

    @classmethod
    def counts_by_priority(cls):
        rows = db.session.query(cls.priority, db.func.count()).group_by(cls.priority).all()
        return dict(rows)

    @classmethod
    def counts_by_category(cls):
        rows = db.session.query(cls.category_id, db.func.count()).group_by(cls.category_id).all()
        return dict(rows)

    @classmethod
    def counts_by_user(cls):
        rows = db.session.query(cls.user_id, db.func.count()).group_by(cls.user_id).all()
        return dict(rows)

    @classmethod
    def done_counts_by_user(cls):
        rows = (
            db.session.query(cls.user_id, db.func.count())
            .filter(cls.status == 'done')
            .group_by(cls.user_id)
            .all()
        )
        return dict(rows)
