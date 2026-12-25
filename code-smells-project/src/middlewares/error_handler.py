import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

from .errors import AppError

logger = logging.getLogger(__name__)


def registrar(app):
    @app.errorhandler(AppError)
    def _tratar_app_error(err):
        corpo = {"erro": err.message, **err.payload}
        return jsonify(corpo), err.status

    @app.errorhandler(OverflowError)
    def _tratar_numero_fora_da_faixa(_err):
        # ids da URL maiores que o inteiro do SQLite
        return jsonify({"erro": "Número fora da faixa permitida"}), 400

    @app.errorhandler(Exception)
    def _tratar_erro_inesperado(err):
        if isinstance(err, HTTPException):
            return err
        logger.exception("Erro inesperado")
        return jsonify({"erro": "Erro interno"}), 500
