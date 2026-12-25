from flask import jsonify

from ..models import admin_model


def resetar():
    admin_model.resetar()
    return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200
