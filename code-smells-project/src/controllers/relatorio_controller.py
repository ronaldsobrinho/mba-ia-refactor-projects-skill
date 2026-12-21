from flask import jsonify

from src.models import relatorio_model


def relatorio_vendas():
    relatorio = relatorio_model.vendas()
    return jsonify({"dados": relatorio, "sucesso": True}), 200
