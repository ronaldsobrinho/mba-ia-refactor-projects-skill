from flask import Blueprint

from ..controllers import relatorio_controller
from ..middlewares.auth import exigir_admin

bp = Blueprint("relatorios", __name__)

bp.add_url_rule("/relatorios/vendas", view_func=exigir_admin(relatorio_controller.vendas), methods=["GET"])
