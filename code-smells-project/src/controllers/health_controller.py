from flask import jsonify

from ..models import health_model


def verificar():
    return jsonify({
        "status": "ok",
        "database": "connected",
        "counts": health_model.contagens(),
        "versao": "1.0.0",
        "ambiente": "producao",
    }), 200
