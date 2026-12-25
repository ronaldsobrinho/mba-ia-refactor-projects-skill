from flask import Blueprint

from ..controllers import admin_controller
from ..middlewares.auth import exigir_admin

bp = Blueprint("admin", __name__)

bp.add_url_rule("/admin/reset-db", view_func=exigir_admin(admin_controller.resetar), methods=["POST"])
