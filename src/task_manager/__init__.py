"""Flask приложение для менеджера задач."""

import os
from flask import Flask
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

# Создаём экземпляры расширений
db = SQLAlchemy()
migrate = Migrate()

def create_app(config=None):
    """Фабрика приложения Flask."""
    app = Flask(__name__)

    # Конфигурация
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
        'DATABASE_URL', 
        'sqlite:///tasks.db'
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Инициализация расширений
    db.init_app(app)
    migrate.init_app(app, db)

    with app.app_context():
        from . import models

    # Подключаем blueprint для веб-интерфейса
    from .api import routes
    app.register_blueprint(routes.bp)

    # ПОДКЛЮЧАЕМ API BLUEPRINT
    from .api_v1 import routes as api_routes
    app.register_blueprint(api_routes.api_bp)

    # CLI команда
    @app.cli.command("hello")
    def hello_command():
        from .cli import hello
        hello()

    return app

    @app.cli.command("hello")
    def hello_command():
        """Запустить старое CLI-приветствие."""
        from .cli import hello
        hello()
    return app