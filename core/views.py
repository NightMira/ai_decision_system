from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required

from .models import (
    Chat,
    Profile, 
    Response, 
    UserRequest, 
    UserSettings
)

from .services.ai_service import generate_response
from .forms import (
    RegisterForm,
    ProfileSetupForm,
    UserSettingsForm,
)

def register_view(request):
    if request.user.is_authenticated:
        return redirect("chat_list")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()

            Profile.objects.get_or_create(
                user=user,
                defaults={
                    "email": user.email,
                },
            )

            UserSettings.objects.get_or_create(
                user=user,
            )

            login(request, user)
            return redirect("profile_setup")
    else:
        form = RegisterForm()

    return render(
        request,
        "registration/register.html",
        {
            "form": form,
        },
    )

@login_required
def update_settings_view(request):
    settings_obj, _ = UserSettings.objects.get_or_create(
        user=request.user,
    )

    if request.method == "POST":
        theme = request.POST.get("theme")
        language = request.POST.get("language")

        if theme in {"system", "light", "dark"}:
            settings_obj.theme = theme

        if language in {"ru", "en"}:
            settings_obj.language = language

        settings_obj.save()

    return redirect(request.META.get("HTTP_REFERER", "chat_list"))

@login_required
def chat_view(request):
    user = request.user
    answer = None
    elapsed = None
    prompt = ""

    # Определяем активный чат
    chat_id = request.POST.get("chat_id") or request.GET.get("chat")
    chat = None

    if chat_id:
        chat = get_object_or_404(
            Chat,
            id=chat_id,
            user=user,
        )

    # Обработка нового запроса
    if request.method == "POST":
        prompt = request.POST.get("prompt", "").strip()

        if prompt:
            # Создание нового чата при первом сообщении
            if chat is None:
                chat = Chat.objects.create(
                    user=user,
                    title=prompt[:50],
                )

            # Сохраняем запрос пользователя
            user_request = UserRequest.objects.create(
                user=user,
                chat=chat,
                text=prompt,
                status="PROCESSING",
            )

            try:
                # Генерация ответа модели
                answer, elapsed = generate_response(prompt)

                # Сохраняем ответ
                Response.objects.create(
                    request=user_request,
                    recommendation=answer,
                    processing_time=elapsed,
                )

                # Обновляем статус запроса
                user_request.status = "COMPLETED"
                user_request.save(
                    update_fields=[
                        "status",
                        "updated_at",
                    ]
                )

                # Обновляем время последней активности чата
                chat.save()

            except Exception as exc:
                answer = f"Ошибка генерации: {exc}"

                # Фиксируем ошибку
                user_request.status = "ERROR"
                user_request.save(
                    update_fields=[
                        "status",
                        "updated_at",
                    ]
                )

    # Получаем список чатов текущего пользователя
    chats = Chat.objects.filter(
        user=user
    ).order_by("-updated_at")

    # Формируем историю сообщений
    messages = []

    if chat:
        requests = (
            UserRequest.objects.filter(chat=chat)
            .select_related("response")
            .order_by("created_at")
        )

        for req in requests:
            # Сообщение пользователя
            messages.append(
                {
                    "role": "user",
                    "content": req.text,
                    "created_at": req.created_at,
                }
            )

            # Ответ модели
            if hasattr(req, "response"):
                messages.append(
                    {
                        "role": "assistant",
                        "content": req.response.recommendation,
                        "created_at": req.response.created_at,
                        "elapsed": req.response.processing_time,
                    }
                )

    # Отображаем интерфейс чата
    return render(
        request,
        "chat.html",
        {
            "prompt": prompt,
            "answer": answer,
            "elapsed": elapsed,
            "chat": chat,
            "chats": chats,
            "messages": messages,
        },
    )

@login_required
def profile_setup_view(request):
    profile, _ = Profile.objects.get_or_create(
        user=request.user,
        defaults={
            "email": request.user.email,
        },
    )

    # Пользователь решил пропустить заполнение профиля
    if request.method == "POST" and "skip" in request.POST:
        return redirect("chat_list")

    if request.method == "POST":
        form = ProfileSetupForm(
            request.POST,
            request.FILES,
            instance=profile,
        )

        if form.is_valid():
            profile = form.save()

            if profile.email and request.user.email != profile.email:
                request.user.email = profile.email
                request.user.save(update_fields=["email"])

            return redirect("chat_list")
    else:
        form = ProfileSetupForm(instance=profile)

    return render(
        request,
        "profile_setup.html",
        {
            "form": form,
        },
    )

@login_required
def profile_view(request):
    profile, _ = Profile.objects.get_or_create(
        user=request.user,
        defaults={
            "email": request.user.email,
        },
    )

    return render(
        request,
        "profile.html",
        {
            "profile": profile,
        },
    )

@login_required
def logout_view(request):
    logout(request)
    return redirect("login")