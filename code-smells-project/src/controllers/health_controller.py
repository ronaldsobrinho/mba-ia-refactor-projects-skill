from flask import jsonify

from ..config.settings import Settings
from ..constants import VERSAO_API
from ..models import health_model


def verificar():
    return jsonify({
        "status": "ok",
        "database": "connected",
        "counts": health_model.contagens(),
        "versao": VERSAO_API,
        "ambiente": Settings.AMBIENTE,
    }), 200
