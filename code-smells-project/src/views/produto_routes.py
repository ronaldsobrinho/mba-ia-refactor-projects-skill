from flask import Blueprint

from ..controllers import produto_controller
from ..middlewares.auth import exigir_admin

bp = Blueprint("produtos", __name__)

bp.add_url_rule("/produtos", view_func=produto_controller.listar, methods=["GET"])
bp.add_url_rule("/produtos/busca", view_func=produto_controller.buscar_todos, methods=["GET"])
bp.add_url_rule("/produtos/<int:produto_id>", view_func=produto_controller.buscar, methods=["GET"])
bp.add_url_rule("/produtos", view_func=exigir_admin(produto_controller.criar), methods=["POST"])
bp.add_url_rule("/produtos/<int:produto_id>", view_func=exigir_admin(produto_controller.atualizar), methods=["PUT"])
bp.add_url_rule(
    "/produtos/<int:produto_id>",
    view_func=exigir_admin(produto_controller.deletar),
    methods=["DELETE"],
)
