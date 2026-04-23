"""REST API для менеджера задач (версия 1)."""

import json

from flask import Blueprint, jsonify, request, Response, current_app
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature
from .. import db
from ..models import Task, User

# Создаем blueprint для API с префиксом /api/v1
api_bp = Blueprint('api', __name__, url_prefix='/api/v1')

def json_response(data, status=200):
    """Универсальная функция для возврата JSON с поддержкой UTF-8."""
    return Response(
        json.dumps(data, ensure_ascii=False),
        status=status,
        mimetype='application/json'
    )

@api_bp.route('/register', methods=['POST'])
def register():
    """Регистрация нового пользователя.

    POST /api/v1/register
    Body: {"username": "john", "email": "john@example.com", "password": "secret"}
    Response: 201 {"id": 1, "username": "john", "email": "john@example.com", ...}
    """
    data = request.get_json()

    # Валидация: проверяем, что все поля есть
    if not data:
        return json_response({'error': 'No data provided'}, 400)

    if not data.get('username') or not data['username'].strip():
        return json_response({'error': 'Username is required'}, 400)

    if not data.get('email') or not data['email'].strip():
        return json_response({'error': 'Email is required'}, 400)

    if not data.get('password'):
        return json_response({'error': 'Password is required'}, 400)

    # Проверка уникальности
    if User.query.filter_by(username=data['username'].strip()).first():
        return json_response({'error': 'Username already exists'}, 400)

    if User.query.filter_by(email=data['email'].strip()).first():
        return json_response({'error': 'Email already exists'}, 400)

    # Проверка длины пароля
    if len(data['password']) < 6:
        return json_response({'error': 'Password must be at least 6 characters'}, 400)

    # Создаем пользователя
    user = User(
        username=data['username'].strip(),
        email=data['email'].strip()
    )
    user.set_password(data['password'])

    db.session.add(user)
    db.session.commit()

    return json_response(user.to_dict(), 201)


@api_bp.route('/login', methods=['POST'])
def login():
    """Вход пользователя и получение токена.

    POST /api/v1/login
    Body: {"username": "john", "password": "secret"}
    Response: 200 {"token": "eyJ1c2VyX2lkIjoiMSJ9.xxx"}
    """
    data = request.get_json()

    if not data:
        return json_response({'error': 'No data provided'}, 400)

    username = data.get('username', '').strip()
    password = data.get('password', '')

    if not username or not password:
        return json_response({'error': 'Username and password are required'}, 400)

    # Ищем пользователя
    user = User.query.filter_by(username=username).first()

    # Проверяем пароль
    if not user or not user.check_password(password):
        return json_response({'error': 'Invalid credentials'}, 401)

    # Генерируем и возвращаем токен
    token = user.get_token()

    return json_response({'token': token}, 200)

@api_bp.before_request
def before_request():
    """Проверяет токен перед каждым запросом.

    Это middleware — выполняется ДО того, как Flask вызовет нужную функцию.
    """
    # Пропускаем эндпоинты регистрации и логина (там нет токена)
    if request.endpoint in ['api.register', 'api.login']:
        return

    # Получаем токен из заголовка Authorization
    token = request.headers.get('Authorization')
    if not token or not token.startswith('Bearer '):
        return json_response({'error': 'Missing or invalid token format'}, 401)

    # Извлекаем сам токен (без префикса "Bearer ")
    token = token.split(' ')[1]

    # Создаем сериализатор для расшифровки
    s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])

    try:
        # Расшифровываем токен и проверяем, что он не старше 1 часа (3600 сек)
        user_id = s.loads(token, max_age=3600)
        user = User.query.get(user_id)

        if not user:
            return json_response({'error': 'User not found'}, 401)

        # Сохраняем пользователя в объекте запроса для использования в эндпоинтах
        request.current_user = user

    except SignatureExpired:
        return json_response({'error': 'Token has expired'}, 401)
    except BadSignature:
        return json_response({'error': 'Invalid token'}, 401)

@api_bp.route('/tasks', methods=['GET'])
def get_tasks():
    """Получить список всех задач текущего пользователя."""
    tasks = Task.query.filter_by(user_id=request.current_user.id)\
        .order_by(Task.created_at.desc()).all()
    return json_response([task.to_dict() for task in tasks])


@api_bp.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    """Получить задачу по ID (только если она принадлежит пользователю)."""
    task = Task.query.filter_by(
        id=task_id,
        user_id=request.current_user.id
    ).first()

    if not task:
        return json_response({'error': 'Task not found'}, 404)

    return json_response(task.to_dict())


@api_bp.route('/tasks', methods=['POST'])
def create_task():
    """Создать новую задачу."""
    data = request.get_json()

    if not data:
        return json_response({'error': 'No data provided'}, 400)

    if not data.get('title') or not data['title'].strip():
        return json_response({'error': 'Title is required'}, 400)

    try:
        task = Task(
            title=data['title'].strip(),
            description=data.get('description', '').strip(),
            priority=int(data.get('priority', 1)),
            user_id=request.current_user.id
        )
    except (TypeError, ValueError):
        return json_response({'error': 'Invalid priority value'}, 400)

    db.session.add(task)
    db.session.commit()

    return json_response(task.to_dict(), 201)


@api_bp.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    """Обновить задачу (только если она принадлежит пользователю)."""
    task = Task.query.filter_by(
        id=task_id,
        user_id=request.current_user.id
    ).first()

    if not task:
        return json_response({'error': 'Task not found'}, 404)

    data = request.get_json()

    if not data:
        return json_response({'error': 'No data provided'}, 400)

    try:
        if 'title' in data:
            if not data['title'] or not data['title'].strip():
                return json_response({'error': 'Title cannot be empty'}, 400)
            task.title = data['title'].strip()

        if 'description' in data:
            task.description = data['description'].strip() if data['description'] else ''

        if 'status' in data:
            # Валидация статуса
            valid_statuses = ['new', 'in_progress', 'done']
            if data['status'] not in valid_statuses:
                return json_response({'error': f'Invalid status. Use: {valid_statuses}'}, 400)
            task.status = data['status']

        if 'priority' in data:
            priority = int(data['priority'])
            if priority < 1 or priority > 5:
                return json_response({'error': 'Priority must be between 1 and 5'}, 400)
            task.priority = priority

    except (TypeError, ValueError):
        return json_response({'error': 'Invalid data format'}, 400)

    db.session.commit()
    return json_response(task.to_dict())


@api_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """Удалить задачу (только если она принадлежит пользователю)."""
    task = Task.query.filter_by(
        id=task_id,
        user_id=request.current_user.id
    ).first()

    if not task:
        return json_response({'error': 'Task not found'}, 404)

    db.session.delete(task)
    db.session.commit()

    return '', 204