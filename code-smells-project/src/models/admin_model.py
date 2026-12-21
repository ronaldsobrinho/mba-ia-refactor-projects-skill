from src.database import get_db

# ordem que respeita as dependências de chave estrangeira na exclusão
TABELAS_EM_ORDEM_DE_EXCLUSAO = ("itens_pedido", "pedidos", "produtos", "usuarios")


def resetar_banco():
    db = get_db()
    with db:
        for tabela in TABELAS_EM_ORDEM_DE_EXCLUSAO:
            db.execute(f"DELETE FROM {tabela}")  # nomes fixos no código, nunca vindos do cliente
    return True


def executar_sql(sql):
    db = get_db()
    cursor = db.execute(sql)
    if sql.strip().upper().startswith("SELECT"):
        rows = cursor.fetchall()
        return {"tipo": "select", "dados": [dict(row) for row in rows]}
    db.commit()
    return {"tipo": "comando"}
