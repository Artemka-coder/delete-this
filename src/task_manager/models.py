"""Модели данных для менеджера задач."""

from typing import Any, Dict
from datetime import datetime, timezone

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
    priority = db.Column(db.Integer, default=3)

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

    def to_dict(self) -> Dict[str, Any]:
        """Преобразует задачу в словарь для сохранения в JSON."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
            "priority": self.priority,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Task":
        """Создает задачу из словаря (загруженного из JSON)."""
        task = cls(
            title=data["title"],
            description=data.get("description", ""),
        )
        task.id=data["id"]

        # Восстанавливаем статус, если он есть в данных
        if "status" in data:
            task.status = data["status"]

        # Восстанавливаем дату создания, если она есть
        if "created_at" in data:
            # Преобразуем строку обратно в datetime
            task.created_at = datetime.fromisoformat(data["created_at"])
        else:
            task.created_at = datetime.now(timezone.utc)

        return task
