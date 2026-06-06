from django.http import JsonResponse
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
from .services.ai_service import generate_chat_title, generate_response, OLLAMA_MODEL
from .forms import (
    FeedbackForm,
    RegisterForm,
    ProfileEditForm,
    UserSettingsForm,
)

from asgiref.sync import sync_to_async
import asyncio

@login_required
def chat_view(request):
    """Основное представление чата"""
    user = request.user
    answer = None
    elapsed = None
    prompt = ""

    chat_id = request.POST.get("chat_id") or request.GET.get("chat")
    chat = None

    if chat_id:
        chat = get_object_or_404(Chat, id=chat_id, user=user)

    if request.method == "POST":
        prompt = request.POST.get("prompt", "").strip()

        if prompt:
            if not chat:
                chat = Chat.objects.create(
                    user=user,
                    title="Новый чат"
                )

            user_request = UserRequest.objects.create(
                user=user,
                chat=chat,
                text=prompt,
                status="PROCESSING",
            )

            try:
                answer, elapsed = generate_response(prompt, chat=chat)

                Response.objects.create(
                    request=user_request,
                    recommendation=answer,
                    processing_time=elapsed,
                    model_name=OLLAMA_MODEL,
                )

                user_request.status = "COMPLETED"
                user_request.save(update_fields=["status", "updated_at"])

                # ==================== АСИНХРОННОЕ АВТО-НАЗВАНИЕ ====================
                if chat.title == "Новый чат" or len(chat.title) < 10:
                    # Запускаем генерацию названия в фоне, не блокируя ответ пользователю
                    asyncio.create_task(generate_chat_title_async(chat, prompt, answer))

                chat.save()

            except Exception as exc:
                answer = f"Ошибка генерации: {exc}"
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
                "id": req.id,
                "role": "user",
                "content": req.text,
                "created_at": req.created_at,
            })
            # Ответ модели
            if hasattr(req, "response") and req.response:
                messages.append({
                    "id": req.response.id,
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

# ==================== АСИНХРОННАЯ ГЕНЕРАЦИЯ ЗАГОЛОВКА ====================
async def generate_chat_title_async(chat, prompt, answer):
    """Асинхронная генерация названия чата"""
    try:
        new_title = generate_chat_title(prompt, answer)
        if new_title and len(new_title.strip()) > 5:
            chat.title = new_title.strip()[:60]
            await sync_to_async(chat.save)()
            print(f"[Auto Title] Updated: {chat.title}")
    except Exception as e:
        print(f"[Auto Title] Background error: {e}")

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
def global_search_view(request):
    query = request.GET.get('q', '').strip()
    if len(query) < 2:
        return JsonResponse({'results': []})

    results = []

    # Поиск в запросах пользователя
    requests = UserRequest.objects.filter(
        user=request.user,
        text__icontains=query
    ).select_related('chat')[:15]

    for req in requests:
        results.append({
            'chat_id': req.chat.id,
            'message_id': req.id,                    # ← важно
            'chat_title': req.chat.title,
            'type': 'user',
            'text': req.text[:150] + ('...' if len(req.text) > 150 else ''),
            'matched': query
        })

    # Поиск в ответах модели
    responses = Response.objects.filter(
        request__user=request.user,
        recommendation__icontains=query
    ).select_related('request__chat')[:15]

    for resp in responses:
        results.append({
            'chat_id': resp.request.chat.id,
            'message_id': resp.request.id,           # ← важно
            'chat_title': resp.request.chat.title,
            'type': 'assistant',
            'text': resp.recommendation[:150] + ('...' if len(resp.recommendation) > 150 else ''),
            'matched': query
        })

    return JsonResponse({'results': results})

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