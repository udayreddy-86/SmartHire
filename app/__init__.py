from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect

db = SQLAlchemy()
csrf = CSRFProtect()

login_manager = LoginManager()
login_manager.login_view = "main.login"


def create_app(test_config=None):
    app = Flask(__name__)

    # Load configuration first
    app.config.from_object("config.Config")
    if test_config:
        app.config.update(test_config)

    # Initialize extensions
    csrf.init_app(app)
    db.init_app(app)
    login_manager.init_app(app)

    # Import every model before the app starts so db.create_all() sees every table.
    from app.models import Application, Job, User  # noqa: F401

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    from app.routes import main
    app.register_blueprint(main)

    return app
