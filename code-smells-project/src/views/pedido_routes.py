from flask import Blueprint

from ..controllers import pedido_controller
from ..middlewares.auth import exigir_admin, exigir_login, exigir_proprio_ou_admin

bp = Blueprint("pedidos", __name__)

bp.add_url_rule("/pedidos", view_func=exigir_login(pedido_controller.criar), methods=["POST"])
bp.add_url_rule("/pedidos", view_func=exigir_admin(pedido_controller.listar_todos), methods=["GET"])
bp.add_url_rule("/pedidos/usuario/<int:usuario_id>", view_func=exigir_proprio_ou_admin(pedido_controller.listar_por_usuario), methods=["GET"])
bp.add_url_rule("/pedidos/<int:pedido_id>/status", view_func=exigir_admin(pedido_controller.atualizar_status), methods=["PUT"])
