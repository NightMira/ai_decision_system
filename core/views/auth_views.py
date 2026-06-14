# core/views/auth_views.py
"""
Представления, связанные с аутентификацией пользователя:
регистрация (создание аккаунта) и выход.
Вход обрабатывается через API (JWT токены).
"""

"""
core/views/auth.py

Представления для аутентификации через HTML-страницы.

Правила:
1. Все формы используют CSRF-защиту
2. Пароли передаются через POST (никогда в URL)
3. JWT-токены устанавливаются в httpOnly куки
4. После входа — редирект на страницу чатов
5. Ошибки показываются на той же странице (не отдельная страница ошибок)
"""

import logging
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as django_login, logout as django_logout
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_protect
from django.utils.http import url_has_allowed_host_and_scheme
from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken

from api.v0.authentication import set_jwt_cookies, clear_jwt_cookies

logger = logging.getLogger(__name__)
User = get_user_model()


# ──────────────────────────────────────────────────────────────
# Регистрация
# ──────────────────────────────────────────────────────────────

@csrf_protect
@require_http_methods(["GET", "POST"])
def register_view(request):
    """
    Страница регистрации.

    GET  /register/  — показать форму
    POST /register/  — создать пользователя

    Процесс:
    1. Показываем пустую форму (GET)
    2. Получаем данные формы (POST)
    3. Валидируем:
       - Все поля заполнены
       - Username не занят
       - Email не занят
       - Пароль совпадает с подтверждением
       - Пароль не менее 8 символов
    4. Создаём пользователя
    5. Аутентифицируем (входим)
    6. Устанавливаем JWT-куки
    7. Редирект на чаты

    Шаблон: core/auth/register.html
    """
    
    # Если пользователь уже вошёл — редирект на чаты
    if request.user.is_authenticated:
        return redirect('chat_list')
    
    context = {
        'title': 'Регистрация',
        'errors': {},
        'form_data': {},
    }
    
    if request.method == 'POST':
        # ── Собираем данные из формы ──
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        password_confirm = request.POST.get('password_confirm', '')
        
        # Сохраняем для повторного показа формы
        context['form_data'] = {
            'username': username,
            'email': email,
        }
        
        # ── Валидация ──
        errors = {}
        
        # Username
        if not username:
            errors['username'] = 'Имя пользователя обязательно'
        elif len(username) < 3:
            errors['username'] = 'Имя пользователя должно быть не менее 3 символов'
        elif not username.replace('_', '').replace('-', '').isalnum():
            errors['username'] = 'Только буквы, цифры, _ и -'
        elif User.objects.filter(username=username).exists():
            errors['username'] = 'Это имя пользователя уже занято'
        
        # Email
        if not email:
            errors['email'] = 'Email обязателен'
        elif '@' not in email:
            errors['email'] = 'Некорректный email'
        elif User.objects.filter(email__iexact=email).exists():
            errors['email'] = 'Пользователь с таким email уже зарегистрирован'
        
        # Пароль
        if not password:
            errors['password'] = 'Пароль обязателен'
        elif len(password) < 8:
            errors['password'] = 'Пароль должен быть не менее 8 символов'
        elif password.isdigit():
            errors['password'] = 'Пароль не может состоять только из цифр'
        elif password == username:
            errors['password'] = 'Пароль не должен совпадать с именем пользователя'
        
        # Подтверждение пароля
        if password != password_confirm:
            errors['password_confirm'] = 'Пароли не совпадают'
        
        # ── Если есть ошибки — показываем форму снова ──
        if errors:
            context['errors'] = errors
            logger.info(
                'Ошибка регистрации: %s (username="%s", email="%s")',
                list(errors.keys()), username, email,
            )
            return render(request, 'auth/register.html', context, status=400)
        
        # ── Создаём пользователя ──
        try:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
            )
            logger.info(
                'Зарегистрирован новый пользователь: %s (id=%d, email=%s)',
                user.username, user.id, user.email,
            )
        except Exception as e:
            logger.error('Ошибка создания пользователя: %s', e, exc_info=True)
            context['errors']['__all__'] = 'Произошла ошибка при регистрации. Попробуйте позже.'
            return render(request, 'auth/register.html', context, status=500)
        
        # ── Аутентифицируем и устанавливаем JWT ──
        response = _authenticate_and_set_jwt(request, user, redirect_url='chat_list')
        
        # Flash-сообщение об успехе
        messages.success(request, f'Добро пожаловать, @{user.username}!')
        
        return response
    
    # GET-запрос — показываем пустую форму
    return render(request, 'auth/register.html', context)


# ──────────────────────────────────────────────────────────────
# Вход
# ──────────────────────────────────────────────────────────────

@csrf_protect
@require_http_methods(["GET", "POST"])
def login_view(request):
    """
    Страница входа.

    GET  /login/  — показать форму
    POST /login/  — войти

    Процесс:
    1. Показываем форму (GET)
    2. Получаем username/email и пароль (POST)
    3. Аутентифицируем через EmailOrUsernameBackend
    4. Если успех — JWT-куки и редирект
    5. Если ошибка — показываем сообщение

    Шаблон: core/auth/login.html
    """
    
    # Уже вошёл — редирект
    if request.user.is_authenticated:
        return redirect('chat_list')
    
    context = {
        'title': 'Вход',
        'error': None,
        'form_data': {},
        'next': request.GET.get('next', ''),  # Куда редиректить после входа
    }
    
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        remember_me = request.POST.get('remember_me') == 'on'
        
        context['form_data']['username'] = username
        
        # Валидация
        if not username:
            context['error'] = 'Введите имя пользователя или email'
            return render(request, 'auth/login.html', context, status=400)
        
        if not password:
            context['error'] = 'Введите пароль'
            return render(request, 'auth/login.html', context, status=400)
        
        # Аутентификация
        user = authenticate(request, username=username, password=password)
        
        if user is None:
            # Защита от перебора: небольшая задержка
            import time
            time.sleep(0.5)
            
            logger.warning('Неудачная попытка входа: login="%s"', username)
            context['error'] = 'Неверное имя пользователя или пароль'
            return render(request, 'auth/login.html', context, status=401)
        
        # Успешный вход
        logger.info('Пользователь вошёл: %s (id=%d)', user.username, user.id)
        
        # Аутентифицируем и устанавливаем JWT
        response = _authenticate_and_set_jwt(
            request, user,
            redirect_url=context['next'] if context['next'] else 'chat_list',
            remember_me=remember_me,
        )
        
        messages.success(request, f'С возвращением, {user.get_short_name()}!')
        return response
    
    return render(request, 'auth/login.html', context)


# ──────────────────────────────────────────────────────────────
# Выход
# ──────────────────────────────────────────────────────────────

@require_http_methods(["GET", "POST"])
def logout_view(request):
    """
    Выход из системы.

    GET  /logout/  — показать подтверждение
    POST /logout/  — выйти

    Процесс:
    1. Завершаем сессию Django (если есть)
    2. Удаляем JWT-куки
    3. Редирект на страницу входа
    """
    
    if request.user.is_authenticated:
        logger.info('Пользователь вышел: %s (id=%d)', request.user.username, request.user.id)
        
        # Завершаем сессию Django
        django_logout(request)
    
    # Формируем ответ с очисткой JWT-кук
    response = redirect('login')
    response = clear_jwt_cookies(response)
    
    messages.info(request, 'Вы вышли из системы.')
    return response


# ──────────────────────────────────────────────────────────────
# Вспомогательные функции
# ──────────────────────────────────────────────────────────────

def _authenticate_and_set_jwt(request, user, redirect_url='chat_list', remember_me=False):
    """
    Аутентифицировать пользователя и установить JWT-куки.

    Выполняет:
    1. django_login() — сессия Django (для админки)
    2. Создаёт JWT refresh + access токены
    3. Устанавливает httpOnly куки
    4. Формирует редирект
    
    Аргументы:
        user — пользователь
        redirect_url — URL или имя маршрута для редиректа
        remember_me — если True, refresh живёт 30 дней вместо 1 дня
    """
    # Сессия Django (для админки и совместимости)
    django_login(request, user)
    
    # Создаём JWT-токены
    refresh = RefreshToken.for_user(user)
    
    # Если "запомнить меня" — увеличиваем время жизни refresh
    if remember_me:
        refresh.set_exp(lifetime=30 * 24 * 60 * 60)  # 30 дней
    
    # Определяем URL для редиректа
    if isinstance(redirect_url, str) and not redirect_url.startswith('/'):
        # Это имя маршрута — ресолвим
        from django.urls import reverse
        redirect_url = reverse(redirect_url)
    
    # Безопасность: проверяем, что URL разрешён
    if not url_has_allowed_host_and_scheme(
        url=redirect_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        redirect_url = 'chat_list'
    
    # Формируем ответ с куками
    response = redirect(redirect_url)
    response = set_jwt_cookies(
        response,
        user,
        remember_me=remember_me,
    )
    
    return response