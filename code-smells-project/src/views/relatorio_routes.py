from flask import Blueprint

from src.controllers import relatorio_controller

relatorio_bp = Blueprint("relatorios", __name__)

relatorio_bp.add_url_rule(
    "/relatorios/vendas", view_func=relatorio_controller.relatorio_vendas, methods=["GET"]
)
