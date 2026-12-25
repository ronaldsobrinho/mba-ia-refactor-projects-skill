from werkzeug.security import check_password_hash, generate_password_hash

from ..constants import PAPEL_CLIENTE
from ..database.connection import get_db

CAMPOS_PUBLICOS = ("id", "nome", "email", "tipo", "criado_em")


class EmailJaCadastradoError(Exception):
    def __init__(self):
        super().__init__("Email já cadastrado")


def _serializar(row):
    return {campo: row[campo] for campo in CAMPOS_PUBLICOS}


def listar_todos():
    db = get_db()
    rows = db.execute("SELECT * FROM usuarios").fetchall()
    return [_serializar(row) for row in rows]


def buscar_por_id(usuario_id):
    db = get_db()
    row = db.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
    return _serializar(row) if row else None


def criar(nome, email, senha, tipo=PAPEL_CLIENTE):
    db = get_db()
    senha_hash = generate_password_hash(senha)
    # Verificação e inserção no mesmo comando, para cadastros simultâneos não duplicarem o e-mail.
    with db:
        cursor = db.execute(
            "INSERT INTO usuarios (nome, email, senha, tipo) SELECT ?, ?, ?, ? "
            "WHERE NOT EXISTS (SELECT 1 FROM usuarios WHERE email = ?)",
            (nome, email, senha_hash, tipo, email),
        )
    if cursor.rowcount == 0:
        raise EmailJaCadastradoError()
    return cursor.lastrowid


def autenticar(email, senha):
    db = get_db()
    row = db.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
    if row and check_password_hash(row["senha"], senha):
        return _serializar(row)
    return None
