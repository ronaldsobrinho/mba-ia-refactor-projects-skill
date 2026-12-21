from src.database import get_db


def _buscar_com_itens(usuario_id=None):
    db = get_db()

    query = """
        SELECT p.id AS pedido_id, p.usuario_id, p.status, p.total, p.criado_em,
               i.produto_id, i.quantidade, i.preco_unitario, pr.nome AS produto_nome
        FROM pedidos p
        LEFT JOIN itens_pedido i ON i.pedido_id = p.id
        LEFT JOIN produtos pr ON pr.id = i.produto_id
    """
    params = []
    if usuario_id is not None:
        query += " WHERE p.usuario_id = ?"
        params.append(usuario_id)
    query += " ORDER BY p.id, i.id"

    rows = db.execute(query, params).fetchall()

    pedidos = {}
    ordem = []
    for row in rows:
        pedido_id = row["pedido_id"]
        if pedido_id not in pedidos:
            pedidos[pedido_id] = {
                "id": pedido_id,
                "usuario_id": row["usuario_id"],
                "status": row["status"],
                "total": row["total"],
                "criado_em": row["criado_em"],
                "itens": [],
            }
            ordem.append(pedido_id)
        if row["produto_id"] is not None:
            pedidos[pedido_id]["itens"].append(
                {
                    "produto_id": row["produto_id"],
                    "produto_nome": row["produto_nome"] if row["produto_nome"] else "Desconhecido",
                    "quantidade": row["quantidade"],
                    "preco_unitario": row["preco_unitario"],
                }
            )

    return [pedidos[pedido_id] for pedido_id in ordem]


def listar_todos():
    return _buscar_com_itens()


def listar_por_usuario(usuario_id):
    return _buscar_com_itens(usuario_id)


def criar(usuario_id, itens):
    db = get_db()

    produtos_info = {}
    total = 0
    for item in itens:
        row = db.execute("SELECT * FROM produtos WHERE id = ?", (item["produto_id"],)).fetchone()
        if row is None:
            return {"erro": f"Produto {item['produto_id']} não encontrado"}
        if row["estoque"] < item["quantidade"]:
            return {"erro": f"Estoque insuficiente para {row['nome']}"}
        produtos_info[item["produto_id"]] = row
        total += row["preco"] * item["quantidade"]

    with db:
        cursor = db.execute(
            "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, 'pendente', ?)",
            (usuario_id, total),
        )
        pedido_id = cursor.lastrowid

        for item in itens:
            produto = produtos_info[item["produto_id"]]
            db.execute(
                "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
                (pedido_id, item["produto_id"], item["quantidade"], produto["preco"]),
            )
            db.execute(
                "UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
                (item["quantidade"], item["produto_id"]),
            )

    return {"pedido_id": pedido_id, "total": total}


def atualizar_status(pedido_id, novo_status):
    db = get_db()
    with db:
        db.execute("UPDATE pedidos SET status = ? WHERE id = ?", (novo_status, pedido_id))
    return True
