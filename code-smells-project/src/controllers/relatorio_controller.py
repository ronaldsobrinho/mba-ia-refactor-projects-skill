from flask import jsonify

from ..models import relatorio_model


def vendas():
    relatorio = relatorio_model.vendas()
    return jsonify({"dados": relatorio, "sucesso": True}), 200
