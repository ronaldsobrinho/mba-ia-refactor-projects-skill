from ..constants import STATUS_PENDENTE
from ..database.connection import get_db

_QUERY_PEDIDOS = """
    SELECT p.id AS pedido_id, p.usuario_id, p.status, p.total, p.criado_em,
           i.produto_id, i.quantidade, i.preco_unitario, pr.nome AS produto_nome
    FROM pedidos p
    LEFT JOIN itens_pedido i ON i.pedido_id = p.id
    LEFT JOIN produtos pr ON pr.id = i.produto_id
    {filtro}
    ORDER BY p.id
"""


class ProdutoNaoEncontradoError(Exception):
    def __init__(self, produto_id):
        super().__init__(f"Produto {produto_id} não encontrado")


class EstoqueInsuficienteError(Exception):
    def __init__(self, produto_nome):
        super().__init__(f"Estoque insuficiente para {produto_nome}")


def _montar_pedidos(rows):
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
            pedidos[pedido_id]["itens"].append({
                "produto_id": row["produto_id"],
                "produto_nome": row["produto_nome"] or "Desconhecido",
                "quantidade": row["quantidade"],
                "preco_unitario": row["preco_unitario"],
            })
    return [pedidos[pedido_id] for pedido_id in ordem]


def criar(usuario_id, itens):
    db = get_db()
    total = 0.0
    precos = {}

    for item in itens:
        produto = db.execute("SELECT * FROM produtos WHERE id = ?", (item["produto_id"],)).fetchone()
        if produto is None:
            raise ProdutoNaoEncontradoError(item["produto_id"])
        precos[item["produto_id"]] = produto["preco"]
        total += produto["preco"] * item["quantidade"]

    with db:
        cursor = db.execute(
            "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
            (usuario_id, STATUS_PENDENTE, total),
        )
        pedido_id = cursor.lastrowid

        for item in itens:
            atualizadas = db.execute(
                "UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?",
                (item["quantidade"], item["produto_id"], item["quantidade"]),
            ).rowcount
            if atualizadas == 0:
                produto = db.execute("SELECT nome FROM produtos WHERE id = ?", (item["produto_id"],)).fetchone()
                if produto is None:
                    raise ProdutoNaoEncontradoError(item["produto_id"])
                raise EstoqueInsuficienteError(produto["nome"])
            db.execute(
                "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
                (pedido_id, item["produto_id"], item["quantidade"], precos[item["produto_id"]]),
            )

    return {"pedido_id": pedido_id, "total": total}


def listar_todos():
    db = get_db()
    rows = db.execute(_QUERY_PEDIDOS.format(filtro="")).fetchall()
    return _montar_pedidos(rows)


def listar_por_usuario(usuario_id):
    db = get_db()
    rows = db.execute(_QUERY_PEDIDOS.format(filtro="WHERE p.usuario_id = ?"), (usuario_id,)).fetchall()
    return _montar_pedidos(rows)


def atualizar_status(pedido_id, novo_status):
    db = get_db()
    with db:
        cursor = db.execute("UPDATE pedidos SET status = ? WHERE id = ?", (novo_status, pedido_id))
    return cursor.rowcount > 0
