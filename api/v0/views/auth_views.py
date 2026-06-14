# api/v1/views/auth_views.py

from functools import partial

from requests import session
from rest_framework import generics, status, permissions
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import api_view, permission_classes
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from django.utils import timezone

from api.v0 import serializers
from core.models import UserSession

# from api.v1 import serializers
from api.v0.serializers import (
    RegisterSerializer,
    SessionSerializer,
    UserSerializer,
    CustomTokenObtainPairSerializer,
    LogoutSerializer,
    RefreshTokenSerializer
)

# from django.http import JsonResponse
# from django.views.decorators.csrf import csrf_exempt
# from django.views.decorators.http import require_http_methods
# from rest_framework_simplejwt.tokens import RefreshToken
# from rest_framework_simplejwt.exceptions import TokenError
# import json
import logging

# Импортируем из authentication.py, а не дублируем
# from api.v1.authentication import (
#     set_jwt_cookies,
#     clear_jwt_cookies,
#     JWTAuthenticationFromCookie,
#     JWTAuthenticationFromHeader,
# )

logger = logging.getLogger(__name__)
User = get_user_model()


# ──────────────────────────────────────────────
# Эндпоинты
# ──────────────────────────────────────────────

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = (AllowAny,)
    serializer_class = RegisterSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({
            'user': UserSerializer(user).data,
            'message': 'User registered successfully'
        },
        status=status.HTTP_201_CREATED)
    
class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer

class RefreshTokenView(APIView):
    permission_classes = (AllowAny)
    
    def post(self, request):
        serializer = RefreshTokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data, status=status.HTTP_200_OK)

class SessionListView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        sessions = UserSession.objects.filter(
            user=request.user,
            is_active=True
        )
        serializer = SessionSerializer(sessions, many=True)
        return Response(serializer.data)

class LogoutView(APIView):
    permission_classes = (IsAuthenticated)

    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        request.user.last_logout = timezone.now()
        request.user.save(update_fields=['last_logout'])

        return Response(
            {"message": "Succesfully logged out"},
            status=status.HTTP_200_OK
        )

class LogoutAllView(APIView):
    permission_classes = (IsAuthenticated)

    def post(self, request):
        UserSession.objects.filter(
            user=request.user,
            is_active=True
        ).update(is_active=False)

        request.user.last_logout = timezone.now()
        request.user.save(update_fields=['last_logout'])

        return Response(
            {"message": "Succesfully logged out from all devices"},
            status=status.HTTP_200_OK
        )

class UserProfileView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)
    
    def put(self, request):
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


# def register_view(request):
#     """
#     Регистрация нового пользователя.
#     """
#     queryset = User.objects.all()
    

#     try:
#         data = json.loads(request.body)
#     except json.JSONDecodeError:
#         return JsonResponse({'error': 'Неверный формат JSON'}, status=400)

#     username = data.get('username', '').strip()
#     password = data.get('password', '')
#     email = data.get('email', '').strip().lower()

#     # Валидация
#     errors = {}
#     if not username:
#         errors['username'] = 'Имя пользователя обязательно'
#     elif len(username) < 3:
#         errors['username'] = 'Минимум 3 символа'
#     elif User.objects.filter(username=username).exists():
#         errors['username'] = 'Пользователь уже существует'

#     if not email:
#         errors['email'] = 'Email обязателен'
#     elif User.objects.filter(email__iexact=email).exists():
#         errors['email'] = 'Email уже используется'

#     if len(password) < 8:
#         errors['password'] = 'Пароль должен быть не менее 8 символов'

#     if errors:
#         return JsonResponse({'errors': errors}, status=400)

#     # Создаём пользователя
#     user = User.objects.create_user(
#         username=username,
#         password=password,
#         email=email,
#     )

#     logger.info('Регистрация: user=%s (id=%d)', user.username, user.id)

#     # Формируем ответ с куками
#     response = JsonResponse({
#         'status': 'ok',
#         'user': {
#             'id': user.id,
#             'username': user.username,
#             'email': user.email,
#         },
#     }, status=201)

#     return set_jwt_cookies(response, user)



# def login_view(request):
#     """
#     Вход в систему.

#     POST /api/auth/login/
#     Body: {"username": "...", "password": "..."}

#     Возвращает пользователя и устанавливает JWT-куки.
#     """
#     try:
#         data = json.loads(request.body)
#     except json.JSONDecodeError:
#         return JsonResponse({'error': 'Неверный формат JSON'}, status=400)

#     username = data.get('username', '').strip()
#     password = data.get('password', '')

#     if not username or not password:
#         return JsonResponse(
#             {'error': 'Логин и пароль обязательны'},
#             status=400,
#         )

#     # Аутентификация
#     user = authenticate(request, username=username, password=password)

#     if user is None:
#         logger.warning('Неудачный вход: login="%s"', username)
#         return JsonResponse(
#             {'error': 'Неверный логин или пароль'},
#             status=401,
#         )

#     if not user.is_active:
#         return JsonResponse(
#             {'error': 'Аккаунт деактивирован'},
#             status=403,
#         )

#     logger.info('Успешный вход: user=%s (id=%d)', user.username, user.id)

#     # Формируем ответ с куками
#     response = JsonResponse({
#         'status': 'ok',
#         'user': {
#             'id': user.id,
#             'username': user.username,
#             'email': user.email,
#         },
#     })

#     return set_jwt_cookies(response, user)


# def refresh_view(request):
#     """
#     Обновление access токена.

#     POST /api/auth/refresh/
#     Cookie: refresh_token=...

#     Возвращает новый access токен в куке.
#     """
#     refresh_token_value = request.COOKIES.get('refresh_token')

#     if not refresh_token_value:
#         return JsonResponse(
#             {'error': 'Refresh токен отсутствует'},
#             status=401,
#         )

#     try:
#         refresh = RefreshToken(refresh_token_value)

#         response = JsonResponse({'status': 'ok'})

#         # Устанавливаем новый access токен в куку
#         response.set_cookie(
#             key='access_token',
#             value=str(refresh.access_token),
#             httponly=True,
#             secure=False,  # True в продакшене
#             samesite='Strict',
#             max_age=60 * 30,
#             path='/',
#         )

#         logger.debug('Access токен обновлён')

#         return response

#     except TokenError as e:
#         logger.warning('Невалидный refresh токен: %s', e)
#         response = JsonResponse(
#             {'error': 'Сессия истекла. Войдите заново.'},
#             status=401,
#         )
#         return clear_jwt_cookies(response)


# def logout_view(request):
#     """
#     Выход из системы.

#     POST /api/auth/logout/

#     Удаляет JWT-куки.
#     """
#     logger.info('Выход: user=%s', getattr(request, 'user', 'anon'))

#     response = JsonResponse({'status': 'ok'})
#     return clear_jwt_cookies(response)



# def me_view(request):
    # """
    # Информация о текущем пользователе.

    # GET /api/auth/me/
    # Cookie: access_token=... (или Authorization: Bearer ...)

    # Возвращает данные пользователя из JWT.
    # """
    # # Пробуем через заголовок
    # result = None

    # try:
    #     auth = JWTAuthenticationFromHeader()
    #     result = auth.authenticate(request)
    # except Exception:
    #     pass

    # # Если не получилось — пробуем через куку
    # if result is None:
    #     try:
    #         auth = JWTAuthenticationFromCookie()
    #         result = auth.authenticate(request)
    #     except Exception:
    #         pass

    # if result is None:
    #     return JsonResponse(
    #         {'error': 'Не аутентифицирован'},
    #         status=401,
    #     )

    # user, _ = result

    # return JsonResponse({
    #     'status': 'ok',
    #     'user': {
    #         'id': user.id,
    #         'username': user.username,
    #         'email': user.email,
    #         'first_name': user.first_name,
    #         'last_name': user.last_name,
    #         'is_verified': getattr(user, 'is_verified', False),
    #         'avatar_url': user.get_avatar_url() if hasattr(user, 'get_avatar_url') else None,
    #     },
    # })