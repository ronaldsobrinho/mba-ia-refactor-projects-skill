from werkzeug.security import check_password_hash, generate_password_hash

from ..database import get_db

CAMPOS_PUBLICOS = ("id", "nome", "email", "tipo", "criado_em")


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


def criar(nome, email, senha, tipo="cliente"):
    db = get_db()
    senha_hash = generate_password_hash(senha)
    cursor = db.execute(
        "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
        (nome, email, senha_hash, tipo),
    )
    db.commit()
    return cursor.lastrowid


def autenticar(email, senha):
    db = get_db()
    row = db.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
    if row and check_password_hash(row["senha"], senha):
        return _serializar(row)
    return None
