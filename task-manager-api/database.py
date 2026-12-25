import sqlite3
from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError

db = SQLAlchemy()

# Maior inteiro que o SQLite aceita; acima disso o driver levanta OverflowError.
MAX_DB_INTEGER = 2 ** 63 - 1

# O padrão '%termo%' acima de 50000 bytes estoura o limite de LIKE do SQLite.
MAX_SEARCH_BYTES = 50000 - 2


# O SQLite só aplica ForeignKey quando o PRAGMA é ligado em cada conexão.
@event.listens_for(Engine, 'connect')
def _enable_sqlite_foreign_keys(dbapi_connection, _connection_record):
    if isinstance(dbapi_connection, sqlite3.Connection):
        cursor = dbapi_connection.cursor()
        cursor.execute('PRAGMA foreign_keys=ON')
        cursor.close()


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def find_by_id(model, record_id):
    if record_id > MAX_DB_INTEGER:
        return None
    return db.session.get(model, record_id)


def delete_by_id(model, record_id):
    """Devolve False quando outra requisição já apagou o registro."""
    return db.session.execute(db.delete(model).where(model.id == record_id)).rowcount == 1


def commit():
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        raise
