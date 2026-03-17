from flasgger import Swagger
from flask import Flask

from app.config_loader import build_app_config
from app.extensions import db
from app.routes.web_routes import web_blueprint


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.update(build_app_config(test_config))

    db.init_app(app)
    Swagger(app)
    app.register_blueprint(web_blueprint)

    with app.app_context():
        db.create_all()

    return app
