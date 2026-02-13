import json
from pathlib import Path
from .models import Task


class JSONStorage:
    def __init__(self, file_path: str = "tasks.json"):
        self.file_path = Path(file_path)
        self.tasks = self._load_tasks()

    def _load_tasks(self) -> list:
        # Загружает задачи из файла JSON. Если файла нет, возвращает пустой список.
        pass

    def _save_tasks(self) -> None:
        # Сохраняет текущий список задач (self.tasks) в файл JSON.
        pass

    def add_task(self, title: str, description: str = "") -> Task:
        # Создает новую задачу (Task) с уникальным ID, добавляет в self.tasks и сохраняет.
        # Возвращает созданную задачу.
        pass

    def get_all_tasks(self) -> list[Task]:
        # Возвращает список всех задач.
        pass

    def get_task_by_id(self, task_id: int) -> Task | None:
        # Находит и возвращает задачу по ID. Если не найдено, возвращает None.
        pass

    def update_task(self, task_id: int, **kwargs) -> Task | None:
        # Обновляет поля задачи (title, description, status) по ID и сохраняет.
        # Возвращает обновленную задачу или None, если задача не найдена.
        pass

    def delete_task(self, task_id: int) -> bool:
        # Удаляет задачу по ID. Возвращает True, если удаление успешно, иначе False.
        pass