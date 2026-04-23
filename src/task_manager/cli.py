import click
from . import db
from .models import User, Task

@click.group()
def cli():
    """Task Manager CLI — управление задачами из терминала."""
    pass

# ============ РАБОТА С ПОЛЬЗОВАТЕЛЯМИ ============

@cli.command()
@click.option('--username', prompt=True)
@click.option('--email', prompt=True)
@click.option('--password', prompt=True, hide_input=True, confirmation_prompt=True)
def create_user(username, email, password):
    """Создать нового пользователя."""
    if User.query.filter_by(username=username).first():
        click.echo(f"❌ Пользователь {username} уже существует")
        return

    if User.query.filter_by(email=email).first():
        click.echo(f"❌ Email {email} уже используется")
        return

    user = User(username=username, email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    click.echo(f"✅ Пользователь {username} создан (ID: {user.id})")


@cli.command()
@click.option('--username', prompt=True)
@click.option('--password', prompt=True, hide_input=True)
def login(username, password):
    """Проверить вход пользователя (показать токен)."""
    user = User.query.filter_by(username=username).first()
    if user and user.check_password(password):
        click.echo(f"✅ Вход выполнен")
        click.echo(f"   ID: {user.id}")
        click.echo(f"   Токен: {user.get_token()}")
    else:
        click.echo(f"❌ Неверное имя пользователя или пароль")


# ============ РАБОТА С ЗАДАЧАМИ ============

@cli.command()
@click.option('--username', prompt=True)
@click.option('--password', prompt=True, hide_input=True)
def list_tasks(username, password):
    """Показать все задачи пользователя."""
    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        click.echo("❌ Ошибка аутентификации")
        return

    tasks = Task.query.filter_by(user_id=user.id).all()
    if not tasks:
        click.echo("📭 Нет задач")
        return

    for task in tasks:
        status_icon = "✅" if task.status == "done" else "⏳"
        click.echo(f"{status_icon} [{task.id}] {task.title} (приоритет: {task.priority})")


@cli.command()
@click.option('--username', prompt=True)
@click.option('--password', prompt=True, hide_input=True)
@click.option('--title', prompt=True)
@click.option('--description', default='')
@click.option('--priority', default=1, type=int)
def add_task(username, password, title, description, priority):
    """Добавить новую задачу."""
    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        click.echo("Ошибка аутентификации")
        return

    task = Task(
        title=title,
        description=description,
        priority=priority,
        user_id=user.id
    )
    db.session.add(task)
    db.session.commit()
    click.echo(f"Задача '{title}' создана (ID: {task.id})")


@cli.command()
@click.option('--username', prompt=True)
@click.option('--password', prompt=True, hide_input=True)
@click.option('--task-id', type=int, prompt=True)
def complete_task(username, password, task_id):
    """Отметить задачу как выполненную."""
    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        click.echo("Ошибка аутентификации")
        return

    task = Task.query.filter_by(id=task_id, user_id=user.id).first()
    if not task:
        click.echo(f"Задача {task_id} не найдена")
        return

    task.status = "done"
    db.session.commit()
    click.echo(f"Задача '{task.title}' выполнена!")