import sqlite3

from flask import g

from ..config.settings import Settings


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(Settings.DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()
