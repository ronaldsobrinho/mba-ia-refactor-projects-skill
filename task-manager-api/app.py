import logging
from flask import Flask
from flask_cors import CORS
from config.settings import Settings

logging.basicConfig(level=logging.INFO)
from database import db
from middlewares.error_handler import register_error_handlers
from routes.meta_routes import meta_bp
from routes.task_routes import task_bp
from routes.user_routes import user_bp
from routes.category_routes import category_bp
from routes.report_routes import report_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Settings)

    CORS(app, origins=Settings.CORS_ORIGINS)
    db.init_app(app)
    register_error_handlers(app)

    app.register_blueprint(meta_bp)
    app.register_blueprint(task_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(category_bp)
    app.register_blueprint(report_bp)

    with app.app_context():
        db.create_all()

    return app


app = create_app()

if __name__ == '__main__':
    app.run(debug=Settings.DEBUG, host=Settings.HOST, port=Settings.PORT)
