import datetime as dt
from typing import Any, Dict


class Task:
    VALID_STATUSES = ["pending", "in_progress", "completed"]

    def __init__(self, id: int, title: str, description: str = ""):
        self.id = id
        self.title = title
        self.description = description
        self._status = "pending"
        self.created_at = dt.datetime.now()

    def __str__(self):
        return f"[{self.id}] {self.title} - {self.status}"

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        if value not in self.VALID_STATUSES:
            raise ValueError(f"Статус должен быть одним из: {self.VALID_STATUSES}")
        self._status = value

    def to_dict(self) -> Dict[str, Any]:
        """Преобразует задачу в словарь для сохранения в JSON."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "created_at": self.created_at.isoformat(),  # конвертируем datetime в строку
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Task":
        """Создает задачу из словаря (загруженного из JSON)."""
        # Создаем задачу без даты (она установится в __init__ как текущая)
        task = cls(
            id=data["id"],
            title=data["title"],
            description=data.get("description", ""),  # .get на случай, если поля нет
        )

        # Восстанавливаем статус, если он есть в данных
        if "status" in data:
            task.status = data["status"]

        # Восстанавливаем дату создания, если она есть
        if "created_at" in data:
            # Преобразуем строку обратно в datetime
            task.created_at = dt.datetime.fromisoformat(data["created_at"])

        return task
