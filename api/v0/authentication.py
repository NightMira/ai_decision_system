"""
api/v1/authentication.py

Модуль аутентификации.

Объединяет два мира:
1. JWT — для API (заголовок Authorization)
2. Django Session — для HTML-страниц (кука sessionid)

Правила:
- API всегда проверяет JWT (через DRF)
- HTML-страницы могут принимать оба варианта
"""

import logging
from functools import wraps

from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import redirect
from django.contrib.auth import get_user_model

from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.tokens import RefreshToken, AccessToken
from rest_framework import exceptions

logger = logging.getLogger(__name__)
User = get_user_model()


# ══════════════════════════════════════════════════════════════
# 1. JWT-аутентификация через заголовок Authorization
# ══════════════════════════════════════════════════════════════

class JWTAuthenticationFromHeader(JWTAuthentication):
    """
    Стандартная JWT-аутентификация DRF.

    Ищет токен в заголовке:
        Authorization: Bearer eyJhbGciOi...

    Используется в DEFAULT_AUTHENTICATION_CLASSES для API.

    Особенности:
    - Если токен истёк — возвращает 401 (не пробует другие способы)
    - Если токен невалидный — возвращает 401
    - Если заголовка нет — возвращает None (аноним)
    """

    def authenticate(self, request):
        """
        Аутентифицировать запрос.

        Returns:
            (User, token) — если аутентифицирован
            None — если нет токена (анонимный доступ)
        
        Raises:
            AuthenticationFailed — если токен невалидный
        """
        # Получаем заголовок Authorization
        header = self.get_header(request)
        if header is None:
            return None  # Нет заголовка — аноним

        # Извлекаем токен из заголовка (убираем "Bearer ")
        raw_token = self.get_raw_token(header)
        if raw_token is None:
            return None

        try:
            # Валидируем токен
            validated_token = self.get_validated_token(raw_token)
        except TokenError as e:
            logger.warning(
                'JWT (header) невалидный: %s [ip=%s]',
                e, request.META.get('REMOTE_ADDR'),
            )
            raise exceptions.AuthenticationFailed(
                'Токен недействителен или истёк'
            )

        # Получаем пользователя по ID из токена
        user = self.get_user(validated_token)
        if user is None:
            raise exceptions.AuthenticationFailed(
                'Пользователь не найден'
            )

        # Проверяем, что пользователь активен
        if not user.is_active:
            raise exceptions.AuthenticationFailed(
                'Пользователь деактивирован'
            )

        logger.debug(
            'JWT (header) OK: user=%s (id=%d)',
            user.username, user.id,
        )

        return (user, validated_token)

    def get_user(self, validated_token):
        """
        Получить пользователя из валидированного токена.

        Ищет по user_id в payload токена.
        Использует select_related для оптимизации (если нужно).
        """
        try:
            user_id = validated_token[settings.SIMPLE_JWT['USER_ID_CLAIM']]
        except KeyError:
            raise exceptions.AuthenticationFailed(
                'Токен не содержит идентификатор пользователя'
            )

        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            logger.warning(
                'Пользователь из JWT не найден: user_id=%s', user_id
            )
            return None

        return user


# ══════════════════════════════════════════════════════════════
# 2. JWT-аутентификация из httpOnly куки
# ══════════════════════════════════════════════════════════════

class JWTAuthenticationFromCookie(JWTAuthentication):
    """
    JWT-аутентификация, которая ищет токен в httpOnly куке.

    Используется для HTML-страниц, когда фронтенд сохраняет
    access токен в куке, а не в localStorage.

    Ищет токен в:
        Cookie: access_token=eyJhbGciOi...

    Преимущества httpOnly кук:
    - JavaScript не может прочитать (защита от XSS)
    - Автоматически отправляются с каждым запросом
    - Не нужно хранить токен в localStorage
    """

    def authenticate(self, request):
        """
        Аутентифицировать запрос через куку.

        Returns:
            (User, token) — если кука есть и валидна
            None — если куки нет (пробуем другие способы)
        """
        # Достаём токен из куки
        cookie_name = getattr(settings, 'SIMPLE_JWT', {}).get(
            'AUTH_COOKIE', 'access_token'
        )
        raw_token = request.COOKIES.get(cookie_name)

        if raw_token is None:
            return None  # Нет куки — идём дальше

        # Валидируем токен
        try:
            validated_token = self.get_validated_token(raw_token)
        except TokenError as e:
            logger.debug(
                'JWT (cookie) невалидный: %s [user=%s]',
                e, getattr(request.user, 'username', 'anon'),
            )
            # Не выбрасываем исключение — может сработать сессия
            return None

        # Получаем пользователя
        user = self.get_user(validated_token)
        if user is None or not user.is_active:
            return None

        logger.debug(
            'JWT (cookie) OK: user=%s (id=%d)',
            user.username, user.id,
        )

        return (user, validated_token)

    def get_user(self, validated_token):
        """Получить пользователя по ID из токена."""
        try:
            user_id = validated_token[settings.SIMPLE_JWT['USER_ID_CLAIM']]
        except KeyError:
            return None

        try:
            return User.objects.get(id=user_id, is_active=True)
        except User.DoesNotExist:
            return None


# ══════════════════════════════════════════════════════════════
# 3. Мульти-аутентификация (для HTML-страниц)
# ══════════════════════════════════════════════════════════════

class MultiAuthentication:
    """
    Пробует несколько способов аутентификации по очереди.

    Порядок приоритета:
    1. JWT из httpOnly куки access_token
    2. Django Session (стандартная сессия через sessionid)
    3. JWT из заголовка Authorization (если API вызван с кукой)

    Если ни один не сработал — пользователь анонимный.

    Используется в декораторе @login_required_jwt.
    """

    def __init__(self):
        self._jwt_cookie_auth = JWTAuthenticationFromCookie()
        self._jwt_header_auth = JWTAuthenticationFromHeader()

    def authenticate(self, request):
        """
        Попробовать все способы аутентификации.

        Returns:
            (User, token) — если аутентифицирован
            None — если все способы не сработали
        """
        # Способ 1: JWT из куки (основной для HTML-страниц)
        try:
            result = self._jwt_cookie_auth.authenticate(request)
            if result is not None:
                logger.debug(
                    'MultiAuth: аутентифицирован через JWT cookie'
                )
                return result
        except Exception:
            pass  # Кука невалидна — пробуем дальше

        # Способ 2: Django Session (для обратной совместимости и админки)
        if hasattr(request, 'user') and request.user.is_authenticated:
            logger.debug(
                'MultiAuth: аутентифицирован через Django Session'
            )
            return (request.user, None)

        # Способ 3: JWT из заголовка (если фронтенд шлёт оба)
        try:
            result = self._jwt_header_auth.authenticate(request)
            if result is not None:
                logger.debug(
                    'MultiAuth: аутентифицирован через JWT header'
                )
                return result
        except Exception:
            pass

        logger.debug('MultiAuth: не аутентифицирован')
        return None


# ══════════════════════════════════════════════════════════════
# 4. Декоратор для HTML-страниц
# ══════════════════════════════════════════════════════════════

def login_required_jwt(view_func):
    """
    Декоратор для HTML-страниц.

    Принимает любой из способов:
    - JWT в куке access_token
    - Стандартную Django-сессию (sessionid)
    - JWT в заголовке Authorization

    Если ни один не сработал — редирект на страницу входа
    с параметром ?next= для возврата после аутентификации.

    Использование:
        @login_required_jwt
        def my_view(request):
            ...

    Отличается от @login_required:
    - Принимает JWT из кук (не только сессию)
    - Сохраняет URL для редиректа после входа
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        auth = MultiAuthentication()
        result = auth.authenticate(request)

        if result is not None:
            user, _ = result
            # Подменяем request.user на аутентифицированного
            request.user = user
            return view_func(request, *args, **kwargs)

        # Не аутентифицирован — редирект на вход
        from django.urls import reverse
        login_url = reverse('login')
        redirect_url = f'{login_url}?next={request.path}'

        logger.info(
            'Редирект на вход: user=anon, path=%s',
            request.path,
        )

        return redirect(redirect_url)

    return wrapper


# ══════════════════════════════════════════════════════════════
# 5. Декоратор для API (запасной, если не DRF)
# ══════════════════════════════════════════════════════════════

def require_jwt(view_func):
    """
    Декоратор для обычных Django-вьюх, требующих JWT.

    Для DRF-вьюх это не нужно — там работает
    DEFAULT_AUTHENTICATION_CLASSES.

    Полезно для кастомных эндпоинтов, не использующих DRF.

    Использование:
        @require_jwt
        def my_custom_api(request):
            ...
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        auth = JWTAuthenticationFromHeader()
        try:
            result = auth.authenticate(request)
            if result is not None:
                user, _ = result
                request.user = user
                return view_func(request, *args, **kwargs)
        except exceptions.AuthenticationFailed as e:
            return JsonResponse(
                {'error': str(e)},
                status=401,
            )

        return JsonResponse(
            {'error': 'Требуется аутентификация. Передайте токен в заголовке Authorization: Bearer <token>'},
            status=401,
        )

    return wrapper


# ══════════════════════════════════════════════════════════════
# 6. ХЕЛПЕРЫ ДЛЯ РАБОТЫ С JWT-КУКАМИ
# ══════════════════════════════════════════════════════════════

def set_jwt_cookies(response, user, remember_me=False):
    """
    Установить JWT-токены в httpOnly куки.

    Вызывается после успешного входа или регистрации.

    Устанавливает две куки:
    1. access_token  — короткоживущий (30 минут)
    2. refresh_token — долгоживущий (1 день или 30 дней при remember_me)

    Параметры безопасности:
    - httponly=True  — JavaScript не может прочитать (защита от XSS)
    - secure=True    — только по HTTPS (в продакшене)
    - samesite=Strict — кука не отправляется с других сайтов (защита от CSRF)

    Аргументы:
        response   — HttpResponse (обычно redirect)
        user       — аутентифицированный пользователь
        remember_me — если True, refresh живёт 30 дней вместо 1 дня

    Returns:
        response с установленными куками
    """
    # Создаём refresh-токен для пользователя
    refresh = RefreshToken.for_user(user)

    # Если "запомнить меня" — увеличиваем время жизни refresh
    if remember_me:
        refresh.set_exp(
            lifetime=settings.SIMPLE_JWT.get(
                'REMEMBER_ME_LIFETIME',
                30 * 24 * 60 * 60,  # 30 дней
            )
        )

    # Настройки из settings
    cookie_settings = {
        'secure': getattr(settings, 'SIMPLE_JWT', {}).get(
            'AUTH_COOKIE_SECURE',
            not settings.DEBUG,  # В продакшене — только HTTPS
        ),
        'samesite': getattr(settings, 'SIMPLE_JWT', {}).get(
            'AUTH_COOKIE_SAMESITE',
            'Strict',
        ),
    }

    # ── Access токен ────────────────────────────
    access_lifetime = settings.SIMPLE_JWT.get(
        'ACCESS_TOKEN_LIFETIME',
        60 * 30,  # 30 минут
    )
    if isinstance(access_lifetime, int):
        access_max_age = access_lifetime
    else:
        access_max_age = int(access_lifetime.total_seconds())

    response.set_cookie(
        key='access_token',
        value=str(refresh.access_token),
        httponly=True,
        max_age=access_max_age,
        path='/',  # Доступна на всех страницах
        **cookie_settings,
    )

    # ── Refresh токен ───────────────────────────
    refresh_lifetime = settings.SIMPLE_JWT.get(
        'REFRESH_TOKEN_LIFETIME',
        24 * 60 * 60,  # 1 день
    )
    if isinstance(refresh_lifetime, int):
        refresh_max_age = refresh_lifetime
    else:
        refresh_max_age = int(refresh_lifetime.total_seconds())

    if remember_me:
        refresh_max_age = 30 * 24 * 60 * 60  # 30 дней

    response.set_cookie(
        key='refresh_token',
        value=str(refresh),
        httponly=True,
        max_age=refresh_max_age,
        path='/api/auth/',  # Только для эндпоинтов аутентификации
        **cookie_settings,
    )

    logger.info(
        'JWT-куки установлены: user=%s (id=%d), remember_me=%s',
        user.username, user.id, remember_me,
    )

    return response


def clear_jwt_cookies(response):
    """
    Удалить JWT-куки (выход из системы).

    Вызывается при logout.

    Удаляет обе куки:
    - access_token
    - refresh_token

    Аргументы:
        response — HttpResponse

    Returns:
        response с удалёнными куками
    """
    response.delete_cookie(
        'access_token',
        path='/',
    )
    response.delete_cookie(
        'refresh_token',
        path='/api/auth/',
    )

    logger.debug('JWT-куки удалены')

    return response


def refresh_access_token(request):
    """
    Обновить access-токен через refresh-токен из куки.

    Используется когда:
    - access_token истёк (401 от API)
    - refresh_token ещё валиден

    Возвращает:
        (new_access_token, new_refresh_token) — если успех
        None — если refresh_token невалиден или истёк
    """
    refresh_token_value = request.COOKIES.get('refresh_token')

    if not refresh_token_value:
        logger.debug('refresh_token отсутствует в куках')
        return None

    try:
        # Валидируем refresh-токен
        refresh = RefreshToken(refresh_token_value)

        # Создаём новый access-токен
        new_access = str(refresh.access_token)

        # Ротируем refresh-токен (старый становится невалидным)
        if settings.SIMPLE_JWT.get('ROTATE_REFRESH_TOKENS', True):
            refresh.set_jti()
            refresh.set_exp()
            new_refresh = str(refresh)
        else:
            new_refresh = refresh_token_value

        logger.debug('Access-токен обновлён через refresh')

        return (new_access, new_refresh)

    except TokenError as e:
        logger.warning('Не удалось обновить access-токен: %s', e)
        return None
    except Exception as e:
        logger.error('Ошибка обновления access-токена: %s', e, exc_info=True)
        return None


def update_jwt_cookies_in_response(response, access_token, refresh_token=None):
    """
    Обновить JWT-куки в ответе.

    Используется после успешного refresh токенов.

    Аргументы:
        response      — HttpResponse
        access_token  — новый access-токен (строка)
        refresh_token — новый refresh-токен (строка, опционально)
    """
    cookie_settings = {
        'secure': not settings.DEBUG,
        'samesite': 'Strict',
    }

    response.set_cookie(
        key='access_token',
        value=access_token,
        httponly=True,
        max_age=60 * 30,  # 30 минут
        path='/',
        **cookie_settings,
    )

    if refresh_token:
        response.set_cookie(
            key='refresh_token',
            value=refresh_token,
            httponly=True,
            max_age=24 * 60 * 60,  # 1 день
            path='/api/auth/',
            **cookie_settings,
        )

    return response


# ══════════════════════════════════════════════════════════════
# 7. MIDDLEWARE ДЛЯ АВТО-РЕФРЕША
# ══════════════════════════════════════════════════════════════

class JwtRefreshMiddleware:
    """
    Middleware для автоматического обновления access-токена.

    Если access_token истёк, но refresh_token валиден —
    обновляем оба токена в куках автоматически.

    Пользователь не замечает, что токен истёк.

    Подключить в settings.py:
        MIDDLEWARE.insert(0, 'api.v1.authentication.JwtRefreshMiddleware')
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Проверяем access-токен
        access_token = request.COOKIES.get('access_token')

        if access_token:
            try:
                # Пробуем валидировать
                AccessToken(access_token)
            except TokenError:
                # Access истёк — пробуем обновить
                result = refresh_access_token(request)

                if result:
                    # Получили новые токены — сохраним в запрос
                    new_access, new_refresh = result
                    request._new_jwt_access = new_access
                    request._new_jwt_refresh = new_refresh
                    logger.debug(
                        'JWT auto-refresh: токены обновлены'
                    )
                else:
                    # Refresh тоже истёк — пользователю придётся войти заново
                    request._jwt_refresh_failed = True
                    logger.debug(
                        'JWT auto-refresh: оба токена истекли'
                    )

        # Выполняем запрос
        response = self.get_response(request)

        # Если были обновлены токены — устанавливаем новые куки
        if hasattr(request, '_new_jwt_access'):
            update_jwt_cookies_in_response(
                response,
                request._new_jwt_access,
                getattr(request, '_new_jwt_refresh', None),
            )

        return response