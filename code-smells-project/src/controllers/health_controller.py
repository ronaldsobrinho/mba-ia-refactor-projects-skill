from flask import jsonify

from src.models import health_model


def health_check():
    counts = health_model.contagem()
    return jsonify(
        {
            "status": "ok",
            "database": "connected",
            "counts": counts,
            "versao": "1.0.0",
            "ambiente": "producao",
        }
    ), 200
