# src/task_manager/__init__.py
import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager  # ← добавляем импорт
from dotenv import load_dotenv

load_dotenv()

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()  # ← создаем менеджер

def create_app():
    app = Flask(__name__)

    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-key')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///tasks.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)  # ← ПОДКЛЮЧАЕМ менеджер к приложению

    # КУДА ПЕРЕНАПРАВЛЯТЬ НЕАВТОРИЗОВАННЫХ ПОЛЬЗОВАТЕЛЕЙ
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Пожалуйста, войдите в систему.'

    # КАК ЗАГРУЗИТЬ ПОЛЬЗОВАТЕЛЯ ПО ID ИЗ СЕССИИ
    @login_manager.user_loader
    def load_user(user_id):
        from .models import User
        return User.query.get(int(user_id))

    # Регистрируем маршруты
    from .api import routes
    app.register_blueprint(routes.bp)

    from .api_v1 import routes
    app.register_blueprint(routes.api_bp)

    # Регистрируем blueprint для аутентификации (создадим дальше)
    from .auth import routes as auth_routes
    app.register_blueprint(auth_routes.auth_bp)

    return app