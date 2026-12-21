from flask import Blueprint

from src.controllers import admin_controller

admin_bp = Blueprint("admin", __name__)

admin_bp.add_url_rule(
    "/admin/reset-db", view_func=admin_controller.reset_database, methods=["POST"]
)
admin_bp.add_url_rule("/admin/query", view_func=admin_controller.executar_query, methods=["POST"])
