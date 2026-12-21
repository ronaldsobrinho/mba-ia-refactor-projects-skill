import logging
from flask import jsonify
from werkzeug.exceptions import HTTPException

logger = logging.getLogger(__name__)


class AppError(Exception):
    """Erro de domínio: carrega a mensagem e o status HTTP originais da rota."""

    def __init__(self, message, status=400):
        super().__init__(message)
        self.message = message
        self.status = status


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def handle_app_error(err):
        return jsonify({'error': err.message}), err.status

    @app.errorhandler(HTTPException)
    def handle_http_exception(err):
        # 404 de rota inexistente, 405 de método errado etc. seguem como o Flask já respondia
        return err

    @app.errorhandler(Exception)
    def handle_unexpected(err):
        logger.exception('Erro inesperado')
        return jsonify({'error': 'Erro interno'}), 500
