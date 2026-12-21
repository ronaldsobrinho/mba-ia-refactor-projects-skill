import logging

from flask import jsonify, request

from src.middlewares.error_handler import AppError
from src.models import admin_model

logger = logging.getLogger(__name__)


def reset_database():
    admin_model.resetar_banco()
    logger.warning("Banco de dados resetado via /admin/reset-db")
    return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200


def executar_query():
    dados = request.get_json()
    sql = dados.get("sql", "") if dados else ""
    if not sql:
        raise AppError("Query não informada", 400)

    resultado = admin_model.executar_sql(sql)
    if resultado["tipo"] == "select":
        return jsonify({"dados": resultado["dados"], "sucesso": True}), 200
    return jsonify({"mensagem": "Query executada", "sucesso": True}), 200
