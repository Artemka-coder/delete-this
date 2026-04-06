"""Хранилище данных в JSON формате."""

import json
from pathlib import Path
from typing import Optional
from datetime import datetime, timezone

from .models import Task


class JSONStorage:
    """Менеджер для работы с данными."""

    def __init__(self, file_path: str = "tasks.json"):
        """Инициализация менеджера."""
        self.file_path = Path(file_path)
        self.tasks = self._load_tasks()

    def _load_tasks(self) -> list:
        # Загружает задачи из файла JSON. Если файла нет, возвращает пустой список.
        if not self.file_path.exists():
            return []

        with open(self.file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return [Task.from_dict(item) for item in data]

    def _save_tasks(self) -> None:
        # Сохраняет текущий список задач (self.tasks) в файл JSON.
        data = [task.to_dict() for task in self.tasks]
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def add_task(self, title: str, description: str = "") -> Task:
        """Создает новую задачу (Task) с уникальным ID."""
        if not self.tasks:
            new_id = 1
        else:
            new_id = max(task.id for task in self.tasks) + 1
        task = Task( 
            title=title, 
            description=description, 
            status="pending", 
            created_at=datetime.now(timezone.utc) 
        ) 
        task.id = new_id 
        self.tasks.append(task) 
        self._save_tasks() 
        return task

    def get_all_tasks(self) -> list[Task]:
        """Возвращает список всех задач."""
        return self.tasks.copy()

    def get_task_by_id(self, task_id: int) -> Optional[Task]:
        """Находит и возвращает задачу по ID."""
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None

    def update_task(self, task_id: int, **kwargs) -> Optional[Task]:
        """Обновляет поля задачи (title, description, status) по ID и сохраняет."""
        task = self.get_task_by_id(task_id)
        if not task:
            return None

        # Обновляем только переданные поля
        if "title" in kwargs:
            task.title = kwargs["title"]

        if "description" in kwargs:
            task.description = kwargs["description"]

        if "status" in kwargs:
            task.status = kwargs["status"]

        # Сохраняем изменения
        self._save_tasks()

        return task

    def delete_task(self, task_id: int) -> bool:
        """Удаляет задачу по ID. Возвращает True, если удаление успешно, иначе False."""
        for i, task in enumerate(self.tasks):
            if task.id == task_id:
                # Удаляем задачу из списка
                del self.tasks[i]
                # Сохраняем изменения
                self._save_tasks()
                return True
        # Задача не найдена
        return False
