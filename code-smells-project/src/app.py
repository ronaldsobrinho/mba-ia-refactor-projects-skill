import logging

from flask import Flask
from flask_cors import CORS

from .config.settings import Settings
from .database.connection import close_db, get_db
from .database.schema import criar_schema
from .database.seed import popular_se_vazio
from .middlewares.error_handler import registrar as registrar_error_handlers
from .views.admin_routes import bp as admin_bp
from .views.health_routes import bp as health_bp
from .views.home_routes import bp as home_bp
from .views.pedido_routes import bp as pedidos_bp
from .views.produto_routes import bp as produtos_bp
from .views.relatorio_routes import bp as relatorios_bp
from .views.usuario_routes import bp as usuarios_bp


def create_app():
    logging.basicConfig(level=Settings.LOG_LEVEL, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    app = Flask(__name__)
    app.config["SECRET_KEY"] = Settings.SECRET_KEY
    app.config["DEBUG"] = Settings.DEBUG

    CORS(app, origins=Settings.CORS_ORIGINS)

    app.teardown_appcontext(close_db)
    with app.app_context():
        db = get_db()
        criar_schema(db)
        popular_se_vazio(db)

    registrar_error_handlers(app)

    for blueprint in (home_bp, produtos_bp, usuarios_bp, pedidos_bp, relatorios_bp, health_bp, admin_bp):
        app.register_blueprint(blueprint)

    return app
