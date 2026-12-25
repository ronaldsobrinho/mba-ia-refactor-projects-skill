from flask import Blueprint

from ..controllers import health_controller

bp = Blueprint("health", __name__)

bp.add_url_rule("/health", view_func=health_controller.verificar, methods=["GET"])
