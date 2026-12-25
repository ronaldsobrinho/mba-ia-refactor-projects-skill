from sqlalchemy import func
from werkzeug.security import generate_password_hash, check_password_hash

from database import db, find_by_id, utcnow
from utils.helpers import MAX_EMAIL_LENGTH, MAX_NAME_LENGTH, ROLE_ADMIN, ROLE_USER


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(MAX_NAME_LENGTH), nullable=False)
    email = db.Column(db.String(MAX_EMAIL_LENGTH), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default=ROLE_USER)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'active': self.active,
            'created_at': str(self.created_at)
        }

    def set_password(self, pwd):
        self.password = generate_password_hash(pwd)

    def check_password(self, pwd):
        return check_password_hash(self.password, pwd)

    def is_admin(self):
        return self.role == ROLE_ADMIN

    @classmethod
    def find(cls, user_id):
        return find_by_id(cls, user_id)

    @classmethod
    def find_by_email(cls, email):
        return db.session.scalar(db.select(cls).where(cls.email == email))

    @classmethod
    def list_all(cls):
        return db.session.scalars(db.select(cls)).all()

    @classmethod
    def count_all(cls):
        return db.session.scalar(db.select(func.count()).select_from(cls))
