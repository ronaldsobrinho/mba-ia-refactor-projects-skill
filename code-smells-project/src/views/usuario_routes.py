from flask import Blueprint

from ..controllers import usuario_controller
from ..middlewares.auth import exigir_admin, exigir_proprio_ou_admin

bp = Blueprint("usuarios", __name__)

bp.add_url_rule("/usuarios", view_func=exigir_admin(usuario_controller.listar), methods=["GET"])
bp.add_url_rule("/usuarios/<int:usuario_id>", view_func=exigir_proprio_ou_admin(usuario_controller.buscar), methods=["GET"])
bp.add_url_rule("/usuarios", view_func=usuario_controller.criar, methods=["POST"])
bp.add_url_rule("/login", view_func=usuario_controller.login, methods=["POST"])
