"""CLI интерфейс для менеджера задач."""

import click

from .models import Task
from .storage import JSONStorage

storage = JSONStorage()


@click.group(context_settings={"help_option_names": ["-h", "--help"]})
def cli():
    """Умный менеджер задач."""
    pass


@cli.command()
def hello():
    """Показать приветствие."""
    click.echo("Привет от Smart Task CLI!")


@cli.command()
def list():
    """Показать все задачи."""
    tasks = storage.get_all_tasks()
    if not tasks:
        click.echo("Задач пока нет.")
        return

    for task in tasks:
        click.echo(str(task))


@cli.command()
@click.argument("title")
@click.option("--description", "-d", default="", help="Описание задачи")
def add(title, description):
    """Добавить новую задачу."""
    task = storage.add_task(title, description)
    click.echo(f"Задача добавлена: {task}")


@cli.command()
@click.argument("task_id", type=int)
def get(task_id):
    """Показать задачу по ID."""
    task = storage.get_task_by_id(task_id)
    if task:
        click.echo(str(task))
    else:
        click.echo(f"Задача с ID {task_id} не найдена.")


@cli.command()
@click.argument("task_id", type=int)
@click.option("--title", "-t", help="Новый заголовок")
@click.option("--description", "-d", help="Новое описание")
@click.option(
    "--status",
    "-s",
    type=click.Choice(Task.VALID_STATUSES, case_sensitive=False),
    help="Новый статус",
)
def update(task_id, title, description, status):
    """Обновить задачу."""
    # Собираем только те параметры, которые передал пользователь
    kwargs = {}
    if title:
        kwargs["title"] = title
    if description:
        kwargs["description"] = description
    if status:
        kwargs["status"] = status

    if not kwargs:
        click.echo("Не указано ни одного поля для обновления.")
        return

    updated = storage.update_task(task_id, **kwargs)
    if updated:
        click.echo(f"Задача обновлена: {updated}")
    else:
        click.echo(f"Задача с ID {task_id} не найдена.")


@cli.command()
@click.argument("task_id", type=int)
def delete(task_id):
    """Удалить задачу."""
    if storage.delete_task(task_id):
        click.echo(f"Задача с ID {task_id} удалена.")
    else:
        click.echo(f"Задача с ID {task_id} не найдена.")


if __name__ == "__main__":
    cli()
