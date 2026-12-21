from src.database import get_db


def _from_row(row):
    return {
        "id": row["id"],
        "nome": row["nome"],
        "descricao": row["descricao"],
        "preco": row["preco"],
        "estoque": row["estoque"],
        "categoria": row["categoria"],
        "ativo": row["ativo"],
        "criado_em": row["criado_em"],
    }


def listar_todos():
    db = get_db()
    rows = db.execute("SELECT * FROM produtos").fetchall()
    return [_from_row(row) for row in rows]


def buscar_por_id(produto_id):
    db = get_db()
    row = db.execute("SELECT * FROM produtos WHERE id = ?", (produto_id,)).fetchone()
    return _from_row(row) if row else None


def criar(nome, descricao, preco, estoque, categoria):
    db = get_db()
    with db:
        cursor = db.execute(
            "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
            (nome, descricao, preco, estoque, categoria),
        )
    return cursor.lastrowid


def atualizar(produto_id, nome, descricao, preco, estoque, categoria):
    db = get_db()
    with db:
        db.execute(
            "UPDATE produtos SET nome = ?, descricao = ?, preco = ?, estoque = ?, categoria = ? WHERE id = ?",
            (nome, descricao, preco, estoque, categoria, produto_id),
        )
    return True


def deletar(produto_id):
    db = get_db()
    with db:
        # remove também os itens de pedido que apontam para este produto,
        # para não deixar produto_id órfão em itens_pedido (AP-11)
        db.execute("DELETE FROM itens_pedido WHERE produto_id = ?", (produto_id,))
        db.execute("DELETE FROM produtos WHERE id = ?", (produto_id,))
    return True


def buscar(termo, categoria=None, preco_min=None, preco_max=None):
    db = get_db()
    condicoes = []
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

    query = "SELECT * FROM produtos"
    if condicoes:
        query += " WHERE " + " AND ".join(condicoes)

    rows = db.execute(query, params).fetchall()
    return [_from_row(row) for row in rows]
