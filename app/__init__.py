from flask import Flask
from dotenv import load_dotenv

from config import Config
from .extensions import db, login_manager


def create_app(config_object: type[Config] = Config) -> Flask:
    load_dotenv()

    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(config_object)

    db.init_app(app)
    login_manager.init_app(app)

    from .models import User  # noqa: F401

    from .auth.routes import auth_bp
    from .main.routes import main_bp
    from .expenses.routes import expenses_bp
    from .budgets.routes import budgets_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(expenses_bp, url_prefix="/expenses")
    app.register_blueprint(budgets_bp, url_prefix="/budgets")

    with app.app_context():
        db.create_all()

    return app

