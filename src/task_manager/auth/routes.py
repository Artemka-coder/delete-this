from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from urllib.parse import urlparse
from .. import db
from ..models import User

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

# ============= ВХОД =============
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    # Если уже вошли — на главную
    if current_user.is_authenticated:
        return redirect(url_for('tasks.list_tasks'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if not username or not password:
            flash('Заполните все поля', 'danger')
        else:
            # Ищем пользователя в БД
            user = User.query.filter_by(username=username).first()

            # Проверяем пароль
            if user and user.check_password(password):
                login_user(user)  # ← ГЛАВНОЕ: ЗАПОМИНАЕМ ПОЛЬЗОВАТЕЛЯ

                # Безопасный редирект (защита от open redirect)
                next_page = request.args.get('next', '')
                if next_page and urlparse(next_page).netloc:
                    next_page = ''
                return redirect(next_page or url_for('tasks.list_tasks'))
            else:
                flash('Неверное имя пользователя или пароль', 'danger')

    return render_template('auth/login.html')

# ============= РЕГИСТРАЦИЯ =============
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('tasks.list_tasks'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        # Проверки
        if not username or not email or not password:
            flash('Заполните все поля', 'danger')
        elif len(password) < 6:
            flash('Пароль должен быть минимум 6 символов', 'danger')
        elif User.query.filter_by(username=username).first():
            flash('Имя пользователя уже занято', 'danger')
        elif User.query.filter_by(email=email).first():
            flash('Email уже используется', 'danger')
        else:
            try:
                # Создаем пользователя
                user = User(username=username, email=email)
                user.set_password(password)
                db.session.add(user)
                db.session.commit()
                flash('Регистрация успешна! Теперь войдите.', 'success')
                return redirect(url_for('auth.login'))
            except Exception as e:
                db.session.rollback()
                flash('Ошибка при регистрации. Попробуйте позже.', 'danger')

    return render_template('auth/register.html')

# ============= ВЫХОД =============
@auth_bp.route('/logout')
@login_required  # ← только для авторизованных
def logout():
    logout_user()  # ← ЗАБЫВАЕМ ПОЛЬЗОВАТЕЛЯ
    flash('Вы вышли из системы', 'info')
    return redirect(url_for('auth.login'))