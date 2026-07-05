from flask import Flask

from app.config import Config
from app.models import db
from app.routes import api_bp


def create_app(config_class=Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)
    db.init_app(app)
    app.register_blueprint(api_bp, url_prefix="/api")
    return app
