# Task Manager API

REST API для управления задачами на Flask с аутентификацией через JWT-токены.

## Раздел 1. Быстрый старт

### Клонирование репозитория

```bash
git clone <URL_вашего_fork>
cd task-manager-flask
```

### Создание и активация виртуального окружения

**Для Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Для Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Установка зависимостей

```bash
pip install -e .
```

### Настройка переменных окружения

Скопируйте файл `.env.example` в `.env`:

```bash
cp .env.example .env
```

Заполните следующие переменные в файле `.env`:

| Переменная | Описание | Пример значения |
|------------|----------|-----------------|
| `FLASK_APP` | Точка входа приложения | `src.task_manager:create_app` |
| `FLASK_DEBUG` | Режим отладки | `True` или `False` |
| `SECRET_KEY` | Секретный ключ для подписи токенов | `your-very-secret-key-change-this-in-production` |
| `DATABASE_URL` | URL подключения к базе данных | `sqlite:///tasks.db` |

### Применение миграций

```bash
flask db upgrade
```

### Запуск приложения

```bash
flask run
```

Или напрямую через Python:

```bash
python run.py
```

Приложение будет доступно по адресу: `http://127.0.0.1:5000`

---

## Раздел 2. API Эндпоинты

| Метод | Эндпоинт | Требует токен | Описание |
|-------|----------|---------------|----------|
| POST | `/api/v1/register` | ❌ | Регистрация нового пользователя |
| POST | `/api/v1/login` | ❌ | Вход пользователя и получение токена |
| GET | `/api/v1/tasks` | ✅ | Получить список всех задач текущего пользователя |
| POST | `/api/v1/tasks` | ✅ | Создать новую задачу |
| GET | `/api/v1/tasks/{id}` | ✅ | Получить задачу по ID |
| PUT | `/api/v1/tasks/{id}` | ✅ | Обновить задачу по ID |
| DELETE | `/api/v1/tasks/{id}` | ✅ | Удалить задачу по ID |

---

## Раздел 3. Примеры запросов

### 3.1 Регистрация пользователя

**Метод и путь:** `POST /api/v1/register`

**Заголовки:**
```
Content-Type: application/json
```

**Тело запроса:**
```json
{
    "username": "alice",
    "email": "alice@example.com",
    "password": "password123"
}
```

### 3.2 Вход пользователя (получение токена)

**Метод и путь:** `POST /api/v1/login`

**Заголовки:**
```
Content-Type: application/json
```

**Тело запроса:**
```json
{
    "username": "alice",
    "password": "password123"
}
```

**Ответ:** Сервер вернет токен, который нужно использовать в заголовке `Authorization` для защищенных эндпоинтов.

### 3.3 Создание задачи

**Метод и путь:** `POST /api/v1/tasks`

**Заголовки:**
```
Content-Type: application/json
Authorization: Bearer <ваш_токен>
```

**Тело запроса:**
```json
{
    "title": "Изучить API",
    "description": "Разобраться с токенами и middleware",
    "priority": 3
}
```

---

## Раздел 4. Структура ответов

### 4.1 Успешный ответ (200 OK)

Пример ответа для `GET /api/v1/tasks/{id}`:

```json
{
    "id": 1,
    "title": "Изучить API",
    "description": "Разобраться с токенами и middleware",
    "status": "new",
    "priority": 3,
    "user_id": 1,
    "created_at": "2024-01-15T10:30:00"
}
```

### 4.2 Ошибка 400 (Неверные данные)

```json
{
    "error": "Username is required"
}
```

Возможные сообщения об ошибках 400:
- `No data provided` — тело запроса пустое
- `Username is required` — не указано имя пользователя
- `Email is required` — не указан email
- `Password is required` — не указан пароль
- `Username already exists` — пользователь с таким именем уже существует
- `Email already exists` — email уже используется
- `Password must be at least 6 characters` — пароль слишком короткий
- `Title is required` — не указан заголовок задачи
- `Invalid priority value` — неверное значение приоритета

### 4.3 Ошибка 401 (Нет токена или токен истек)

```json
{
    "error": "Missing or invalid token format"
}
```

Возможные сообщения об ошибках 401:
- `Missing or invalid token format` — токен отсутствует или имеет неверный формат
- `Token has expired` — срок действия токена истек (токен действителен 1 час)
- `Invalid token` — токен недействителен
- `User not found` — пользователь не найден
- `Invalid credentials` — неверное имя пользователя или пароль

### 4.4 Ошибка 404 (Задача не найдена)

```json
{
    "error": "Task not found"
}
```

Возникает при попытке получить, обновить или удалить задачу, которая не существует или не принадлежит текущему пользователю.

---

## Раздел 5. CLI команды

| Команда | Описание |
|---------|----------|
| `flask create-user` | Создать нового пользователя. Запрашивает: username, email, password (с подтверждением). Проверяет уникальность имени и email. |
| `flask login` | Проверить вход пользователя. Запрашивает: username, password. Возвращает ID пользователя и токен доступа. |
| `flask list-tasks` | Показать все задачи пользователя. Запрашивает: username, password. Выводит список задач с иконками статуса (✅ — выполнено, ⏳ — в процессе). |
| `flask add-task` | Добавить новую задачу. Запрашивает: username, password, title, description (необязательно), priority (по умолчанию 1). |
| `flask complete-task` | Отметить задачу как выполненную. Запрашивает: username, password, task-id. Устанавливает статус задачи в "done". |

### Примеры использования CLI

```bash
# Создание пользователя
flask create-user

# Вход и получение токена
flask login

# Просмотр задач
flask list-tasks

# Добавление задачи
flask add-task

# Завершение задачи
flask complete-task
```

---

## Дополнительные сведения

### Структура проекта

```
task-manager-flask/
├── src/
│   └── task_manager/
│       ├── __init__.py      # Создание приложения и конфигурация
│       ├── models.py        # Модели базы данных (User, Task)
│       ├── storage.py       # Работа с базой данных
│       ├── cli.py           # CLI команды
│       ├── api_v1/          # REST API маршруты
│       │   └── routes.py
│       ├── auth/            # Маршруты аутентификации
│       │   └── routes.py
│       └── templates/       # HTML шаблоны
├── run.py                   # Точка входа для запуска
├── pyproject.toml           # Зависимости и настройки проекта
└── .env                     # Переменные окружения
```

### Аутентификация

API использует токены на основе `itsdangerous.URLSafeTimedSerializer`. Токен:
- Генерируется при успешном входе (`/api/v1/login`)
- Действует 1 час (3600 секунд)
- Передается в заголовке `Authorization: Bearer <token>`
- Автоматически проверяется middleware перед каждым запросом (кроме `/register` и `/login`)

### Статусы задач

- `new` — новая задача
- `in_progress` — задача в работе
- `done` — задача выполнена

### Приоритеты задач

Числовое значение от 1 до 5, где:
- 1 — наименьший приоритет
- 5 — наибольший приоритет
