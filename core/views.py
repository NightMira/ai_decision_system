from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import (
    Chat,
    Profile,
    Response,
    UserRequest,
    UserSettings,
)
from .services.ai_service import generate_response, OLLAMA_MODEL
from .forms import (
    FeedbackForm,
    RegisterForm,
    ProfileEditForm,
    UserSettingsForm,
)


@login_required
def chat_view(request):
    """Основное представление чата с поддержкой контекстной памяти (Этап 8)"""
    user = request.user
    answer = None
    elapsed = None
    prompt = ""

    # Определяем активный чат
    chat_id = request.POST.get("chat_id") or request.GET.get("chat")
    chat = None

    if chat_id:
        chat = get_object_or_404(Chat, id=chat_id, user=user)

    # Обработка нового сообщения
    if request.method == "POST":
        prompt = request.POST.get("prompt", "").strip()

        if prompt:
            # Создаём новый чат, если пользователь начал без выбора
            if not chat:
                chat = Chat.objects.create(
                    user=user,
                    title=prompt[:60] + ("..." if len(prompt) > 60 else "")
                )

            # Сохраняем запрос пользователя
            user_request = UserRequest.objects.create(
                user=user,
                chat=chat,
                text=prompt,
                status="PROCESSING",
            )

            try:
                # Генерация ответа с полным контекстом диалога
                answer, elapsed = generate_response(prompt, chat=chat)

                # Сохраняем ответ модели
                Response.objects.create(
                    request=user_request,
                    recommendation=answer,
                    processing_time=elapsed,
                    model_name=OLLAMA_MODEL,
                )

                # Обновляем статус
                user_request.status = "COMPLETED"
                user_request.save(update_fields=["status", "updated_at"])

                # Обновляем время активности чата
                chat.save()

            except Exception as exc:
                answer = f"Ошибка генерации ответа: {exc}"
                user_request.status = "ERROR"
                user_request.save(update_fields=["status", "updated_at"])

    # Список всех чатов пользователя для боковой панели
    chats = Chat.objects.filter(user=user).order_by("-updated_at")

    # Формируем историю сообщений для отображения в шаблоне
    messages = []
    if chat:
        requests_qs = UserRequest.objects.filter(
            chat=chat
        ).select_related("response").order_by("created_at")

        for req in requests_qs:
            # Сообщение пользователя
            messages.append({
                "role": "user",
                "content": req.text,
                "created_at": req.created_at,
            })
            # Ответ модели
            if hasattr(req, "response") and req.response:
                messages.append({
                    "role": "assistant",
                    "content": req.response.recommendation,
                    "created_at": req.response.created_at,
                    "elapsed": req.response.processing_time,
                })

    return render(
        request,
        "chat.html",
        {
            "chat": chat,
            "chats": chats,
            "messages": messages,
            "prompt": prompt,
            "answer": answer,
            "elapsed": elapsed,
        }
    )

def register_view(request):
    """Регистрация пользователя"""
    if request.user.is_authenticated:
        return redirect("chat_list")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()

            Profile.objects.get_or_create(
                user=user,
                defaults={"email": user.email}
            )
            UserSettings.objects.get_or_create(user=user)

            login(request, user)
            return redirect("chat_list")
    else:
        form = RegisterForm()

    return render(request, "auth/register.html", {"form": form})


@login_required
def profile_edit_view(request):
    """Редактирование профиля"""
    profile, _ = Profile.objects.get_or_create(
        user=request.user,
        defaults={"email": request.user.email}
    )

    if request.method == "POST":
        form = ProfileEditForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            profile = form.save()

            if profile.email and request.user.email != profile.email:
                request.user.email = profile.email
                request.user.save(update_fields=["email"])

            return redirect("chat_list")
    else:
        form = ProfileEditForm(instance=profile)

    return render(request, "auth/profile_edit.html", {"form": form})


@login_required
def profile_view(request):
    """Просмотр профиля"""
    profile, _ = Profile.objects.get_or_create(
        user=request.user,
        defaults={"email": request.user.email}
    )

    return render(request, "profile.html", {"profile": profile})

# ==================== SETTINGS ====================
@login_required
def settings_view(request):
    settings_obj, _ = UserSettings.objects.get_or_create(user=request.user)

    if request.method == "POST":
        theme = request.POST.get("theme")
        language = request.POST.get("language")

        if theme and theme in dict(UserSettings.THEME_CHOICES):
            settings_obj.theme = theme
        if language and language in dict(UserSettings.LANGUAGE_CHOICES):
            settings_obj.language = language

        settings_obj.save()
        messages.success(request, "Настройки успешно сохранены.")
        return redirect("settings")

    return render(request, "settings.html", {
        "settings": settings_obj,
        "title": "Настройки"
    })


# ==================== ABOUT & HELP ====================
@login_required
def about_view(request):
    return render(request, "about.html", {
        "title": "Сведения о проекте"
    })


@login_required
def help_view(request):
    return render(request, "help.html", {
        "title": "Помощь"
    })


# ==================== FEEDBACK ====================
@login_required
def feedback_view(request):
    from .forms import FeedbackForm

    if request.method == "POST":
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.user = request.user
            feedback.save()
            messages.success(request, "Спасибо! Ваше сообщение отправлено.")
            return redirect("profile")
    else:
        form = FeedbackForm()

    return render(request, "feedback.html", {
        "form": form,
        "title": "Обратная связь"
    })

@login_required
def logout_view(request):
    """Выход из аккаунта"""
    logout(request)
    return redirect("login")