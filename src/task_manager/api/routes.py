"""Маршруты для веб-интерфейса."""

from .. import db
from ..models import Task

from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required, current_user  # ← добавляем
from .. import db
from ..models import Task

bp = Blueprint('tasks', __name__, url_prefix='/tasks')

@bp.route('/')
@login_required  # ← ЗАЩИТА!
def list_tasks():
    """Список задач текущего пользователя."""
    # Показываем ТОЛЬКО задачи текущего пользователя
    tasks = Task.query.filter_by(user_id=current_user.id).order_by(Task.created_at.desc()).all()
    return render_template('tasks/list.html', tasks=tasks)

@bp.route('/<int:task_id>')
@login_required
def show_task(task_id):
    """Страница деталей задачи."""
    # Проверяем, что задача принадлежит пользователю
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    return render_template('tasks/show.html', task=task)

@bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_task():
    """Добавление новой задачи."""
    if request.method == 'POST':
        task = Task(
            title=request.form['title'],
            description=request.form.get('description', ''),
            priority=int(request.form.get('priority', 1)),
            user_id=current_user.id  # ← ПРИВЯЗЫВАЕМ к пользователю
        )
        db.session.add(task)
        db.session.commit()
        return redirect(url_for('tasks.show_task', task_id=task.id))
    return render_template('tasks/add.html')

@bp.route('/<int:task_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_task(task_id):
    """Редактирование задачи."""
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()

    if request.method == 'POST':
        task.title = request.form['title']
        task.description = request.form.get('description', '')
        task.priority = int(request.form.get('priority', 1))
        task.status = request.form['status']
        db.session.commit()
        return redirect(url_for('tasks.show_task', task_id=task.id))

    return render_template('tasks/edit.html', task=task) 

@bp.route('/<int:task_id>/delete', methods=['POST'])
@login_required
def delete_task(task_id):
    """Удаление задачи."""
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    db.session.delete(task)
    db.session.commit()
    return redirect(url_for('tasks.list_tasks'))