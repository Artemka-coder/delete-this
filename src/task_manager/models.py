"""Модели данных для менеджера задач."""

from typing import Any, Dict
from datetime import datetime, timezone
from flask_login import UserMixin
from flask import current_app
from itsdangerous import URLSafeTimedSerializer
from werkzeug.security import generate_password_hash, check_password_hash
from . import db

from sqlalchemy.orm import validates 

from . import db

class Task(db.Model):
    """SQLAlchemy модель задачи."""
    
    __tablename__ = 'tasks'
    # Поля таблицы
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default='')
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    priority = db.Column(db.Integer, default=3)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    VALID_STATUSES = ["pending", "in_progress", "completed"]
    VALID_PRIORITY = [1, 2, 3]

    def __str__(self):
        """Вывод на печать объекта task."""
        return f"[{self.id}] {self.title} - {self.status}"

    @validates('status') 
    def validate_status(self, key, value): 
        if value not in self.VALID_STATUSES: 
            raise ValueError(f"Статус должен быть одним из: {self.VALID_STATUSES}") 
        return value
    
    @validates('priority') 
    def validate_priority(self, key, value): 
        if value not in self.VALID_PRIORITY: 
            raise ValueError(f"Приоритет должен быть одним из: {self.VALID_PRIORITY}") 
        return value

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "priority": self.priority,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    tasks = db.relationship('Task', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_token(self):
        """Создает подписанный токен для API-аутентификации."""
        s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
        return s.dumps(self.id)

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }