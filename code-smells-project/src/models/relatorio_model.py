from ..constants import STATUS_APROVADO, STATUS_CANCELADO, STATUS_PENDENTE
from ..database.connection import get_db

FAIXAS_DESCONTO = ((10000, 0.10), (5000, 0.05), (1000, 0.02))


def _calcular_desconto(faturamento):
    for minimo, percentual in FAIXAS_DESCONTO:
        if faturamento > minimo:
            return faturamento * percentual
    return 0


def vendas():
    db = get_db()

    total_pedidos = db.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0]
    faturamento = db.execute("SELECT SUM(total) FROM pedidos").fetchone()[0] or 0

    contagens_por_status = dict(
        db.execute("SELECT status, COUNT(*) FROM pedidos GROUP BY status").fetchall()
    )

    desconto = _calcular_desconto(faturamento)

    return {
        "total_pedidos": total_pedidos,
        "faturamento_bruto": round(faturamento, 2),
        "desconto_aplicavel": round(desconto, 2),
        "faturamento_liquido": round(faturamento - desconto, 2),
        "pedidos_pendentes": contagens_por_status.get(STATUS_PENDENTE, 0),
        "pedidos_aprovados": contagens_por_status.get(STATUS_APROVADO, 0),
        "pedidos_cancelados": contagens_por_status.get(STATUS_CANCELADO, 0),
        "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos > 0 else 0,
    }
