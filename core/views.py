from django.contrib.auth.models import User
from django.shortcuts import render

from .models import Chat, Response, UserRequest
from .services.ai_service import generate_response


def get_default_user():
    """
    Возвращает технического пользователя для работы системы
    до реализации полноценной регистрации и авторизации.
    """
    user, _ = User.objects.get_or_create(
        username="guest",
        defaults={
            "email": "guest@example.com",
        },
    )
    return user


def chat_view(request):
    answer = None
    elapsed = None
    prompt = ""
    chat = None

    if request.method == "POST":
        prompt = request.POST.get("prompt", "").strip()

        if prompt:
            # Технический пользователь
            user = get_default_user()

            # Создание нового чата
            chat = Chat.objects.create(
                user=user,
                title=prompt[:50],
            )

            # Сохранение запроса
            user_request = UserRequest.objects.create(
                user=user,
                chat=chat,
                text=prompt,
                status="PROCESSING",
            )

            try:
                # Генерация ответа
                answer, elapsed = generate_response(prompt)

                # Сохранение ответа
                Response.objects.create(
                    request=user_request,
                    recommendation=answer,
                    processing_time=elapsed,
                )

                # Обновление статуса
                user_request.status = "COMPLETED"
                user_request.save(update_fields=["status", "updated_at"])

            except Exception as exc:
                answer = f"Ошибка генерации: {exc}"

                user_request.status = "ERROR"
                user_request.save(update_fields=["status", "updated_at"])

    return render(
        request,
        "chat.html",
        {
            "prompt": prompt,
            "answer": answer,
            "elapsed": elapsed,
            "chat": chat,
        },
    )