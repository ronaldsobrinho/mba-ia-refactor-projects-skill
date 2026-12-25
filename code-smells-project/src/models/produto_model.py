from ..database.connection import get_db

CAMPOS = ("id", "nome", "descricao", "preco", "estoque", "categoria", "ativo", "criado_em")


def _serializar(row):
    return {campo: row[campo] for campo in CAMPOS}


def listar_todos():
    db = get_db()
    rows = db.execute("SELECT * FROM produtos").fetchall()
    return [_serializar(row) for row in rows]


def buscar_por_id(produto_id):
    db = get_db()
    row = db.execute("SELECT * FROM produtos WHERE id = ?", (produto_id,)).fetchone()
    return _serializar(row) if row else None


def criar(nome, descricao, preco, estoque, categoria):
    db = get_db()
    cursor = db.execute(
        "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
        (nome, descricao, preco, estoque, categoria),
    )
    db.commit()
    return cursor.lastrowid


def atualizar(produto_id, nome, descricao, preco, estoque, categoria):
    db = get_db()
    db.execute(
        "UPDATE produtos SET nome = ?, descricao = ?, preco = ?, estoque = ?, categoria = ? WHERE id = ?",
        (nome, descricao, preco, estoque, categoria, produto_id),
    )
    db.commit()


def deletar_sem_pedidos(produto_id):
    """Verificação e exclusão no mesmo comando, para nenhum pedido entrar entre as duas."""
    db = get_db()
    with db:
        cursor = db.execute(
            "DELETE FROM produtos WHERE id = ? "
            "AND NOT EXISTS (SELECT 1 FROM itens_pedido WHERE produto_id = ?)",
            (produto_id, produto_id),
        )
    return cursor.rowcount > 0


def buscar(termo=None, categoria=None, preco_min=None, preco_max=None):
    db = get_db()
    condicoes = ["1 = 1"]
    params = []

    if termo:
        condicoes.append("(nome LIKE ? OR descricao LIKE ?)")
        params.extend([f"%{termo}%", f"%{termo}%"])
    if categoria:
        condicoes.append("categoria = ?")
        params.append(categoria)
    if preco_min is not None:
        condicoes.append("preco >= ?")
        params.append(preco_min)
    if preco_max is not None:
        condicoes.append("preco <= ?")
        params.append(preco_max)

    query = "SELECT * FROM produtos WHERE " + " AND ".join(condicoes)
    rows = db.execute(query, params).fetchall()
    return [_serializar(row) for row in rows]
