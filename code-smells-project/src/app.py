from flask import Flask
from flask_cors import CORS

from .config.settings import Settings
from .database import init_app as init_db
from .middlewares.error_handler import registrar as registrar_error_handlers
from .views.admin_routes import bp as admin_bp
from .views.health_routes import bp as health_bp
from .views.home_routes import bp as home_bp
from .views.pedido_routes import bp as pedidos_bp
from .views.produto_routes import bp as produtos_bp
from .views.relatorio_routes import bp as relatorios_bp
from .views.usuario_routes import bp as usuarios_bp


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = Settings.SECRET_KEY
    app.config["DEBUG"] = Settings.DEBUG

    CORS(app, origins=Settings.CORS_ORIGINS)

    init_db(app)
    registrar_error_handlers(app)

    for blueprint in (home_bp, produtos_bp, usuarios_bp, pedidos_bp, relatorios_bp, health_bp, admin_bp):
        app.register_blueprint(blueprint)

    return app
