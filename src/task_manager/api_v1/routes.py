"""REST API для менеджера задач (версия 1)."""

import json

from flask import Blueprint, jsonify, request, Response
from .. import db
from ..models import Task

# Создаем blueprint для API с префиксом /api/v1
api_bp = Blueprint('api', __name__, url_prefix='/api/v1')

@api_bp.before_request
def before_request():
    """Выполняется перед каждым запросом к API."""
    # Здесь позже добавим авторизацию
    pass

@api_bp.route('/tasks', methods=['GET'])
def get_tasks():
    """Получить список всех задач."""
    tasks = Task.query.order_by(Task.created_at.desc()).all()
    return jsonify([task.to_dict() for task in tasks])

def json_response(data, status=200):
    """Универсальная функция для возврата JSON с поддержкой UTF-8."""
    return Response(
        json.dumps(data, ensure_ascii=False, indent=2),
        status=status,
        mimetype='application/json'
    )

def json_response(data, status=200):
    """Универсальная функция для возврата JSON с поддержкой UTF-8."""
    return Response(
        json.dumps(data, ensure_ascii=False, indent=2),
        status=status,
        mimetype='application/json'
    )

@api_bp.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    """Получить задачу по ID."""
    task = Task.query.get_or_404(task_id)
    return json_response(task.to_dict())

@api_bp.route('/tasks', methods=['POST'])
def create_task():
    """Создать новую задачу."""
    data = request.get_json()

    # Валидация: проверяем наличие данных
    if not data:
        return json_response({'error': 'No data provided'}, 400)

    # Валидация: проверяем наличие title
    if 'title' not in data or not data['title'].strip():
        return json_response({'error': 'Title is required and cannot be empty'}, 400)

    # Создаем задачу (валидация priority произойдет в модели)
    try:
        task = Task(
            title=data['title'].strip(),
            description=data.get('description', '').strip(),
            priority=int(data.get('priority', 1))  # Модель сама проверит значение
        )
    except ValueError as e:
        # Ловим ошибки валидации из модели
        return json_response({'error': str(e)}, 400)
    except (TypeError, ValueError) as e:
        return json_response({'error': 'Invalid priority value'}, 400)

    db.session.add(task)
    db.session.commit()

    return json_response(task.to_dict(), 201)

@api_bp.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    """Обновить задачу."""
    task = Task.query.get_or_404(task_id)
    data = request.get_json()

    if not data:
        return json_response({'error': 'No data provided'}, 400)

    # Обновляем поля
    try:
        if 'title' in data:
            if not data['title'] or not data['title'].strip():
                return json_response({'error': 'Title cannot be empty'}, 400)
            task.title = data['title'].strip()

        if 'description' in data:
            task.description = data['description'].strip() if data['description'] else ''

        if 'status' in data:
            task.status = data['status']  # Валидация в модели

        if 'priority' in data:
            task.priority = int(data['priority'])  # Валидация в модели

    except ValueError as e:
        # Ловим ошибки валидации из модели
        return json_response({'error': str(e)}, 400)
    except (TypeError, ValueError):
        return json_response({'error': 'Invalid data format'}, 400)

    db.session.commit()
    return json_response(task.to_dict())

@api_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """Удалить задачу."""
    try:
        task = Task.query.get_or_404(task_id)
        db.session.delete(task)
        db.session.commit()
        return '', 204
    except Exception as e:
        db.session.rollback()
        return json_response({'error': f'Failed to delete task: {str(e)}'}, 500)