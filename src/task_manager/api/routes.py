"""Маршруты для веб-интерфейса."""

from flask import Blueprint, render_template, request, redirect, url_for

from .. import db
from ..models import Task

# Создаем группу маршрутов с префиксом /tasks
bp = Blueprint('tasks', __name__, url_prefix='/tasks')

@bp.route('/')
def list_tasks():
    """Страница со списком всех задач."""
    # Получаем все задачи из БД
    tasks = Task.query.order_by(Task.created_at.desc()).all()

    # Отправляем их в шаблон
    return render_template('tasks/list.html', tasks=tasks)

@bp.route('/<int:task_id>')
def show_task(task_id):
    """Страница деталей задачи."""
    task = Task.query.get_or_404(task_id)
    return render_template('tasks/show.html', task=task)

@bp.route('/add', methods=['GET', 'POST'])
def add_task():
    """Добавление новой задачи."""
    if request.method == 'POST':
        # Получаем данные из формы
        title = request.form['title']
        description = request.form.get('description', '')
        priority = int(request.form.get('priority', 1))

        # Создаем задачу в БД
        task = Task(
            title=title,
            description=description,
            priority=priority
        )
        db.session.add(task)
        db.session.commit()

        # Перенаправляем на страницу созданной задачи
        return redirect(url_for('tasks.show_task', task_id=task.id))

    # GET запрос — показываем форму
    return render_template('tasks/add.html')

@bp.route('/<int:task_id>/edit', methods=['GET', 'POST'])
def edit_task(task_id):
    """Редактирование задачи."""
    task = Task.query.get_or_404(task_id)

    if request.method == 'POST':
        # Получаем статус из формы
        status = request.form['status']

        # Валидация статуса
        if status not in Task.VALID_STATUSES:
            # Можно вернуть ошибку или использовать текущий статус
            status = task.status

        # Обновляем поля
        task.title = request.form['title']
        task.description = request.form.get('description', '')
        task.priority = int(request.form.get('priority', 1))
        task.status = status

        db.session.commit()
        return redirect(url_for('tasks.show_task', task_id=task.id))

    return render_template('tasks/edit.html', task=task)    

@bp.route('/<int:task_id>/delete', methods=['POST']) 
def delete_task(task_id): 
    """Удаление задачи.""" 
    task = Task.query.get_or_404(task_id) 
    db.session.delete(task) 
    db.session.commit() 
    return redirect(url_for('tasks.list_tasks'))