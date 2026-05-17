from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, render, redirect

from .models import Chat, Response, UserRequest
from .services.ai_service import generate_response

from django.contrib.auth import login
from .forms import RegisterForm
from django.contrib.auth.decorators import login_required

def register_view(request):
    if request.user.is_authenticated:
        return redirect("chat_list")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("chat_list")
    else:
        form = RegisterForm()

    return render(request, "registration/register.html", {
        "form": form,
    })

@login_required
def chat_view(request):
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
            if chat is None:
                chat = Chat.objects.create(
                    user=user,
                    title=prompt[:50],
                )

            user_request = UserRequest.objects.create(
                user=user,
                chat=chat,
                text=prompt,
                status="PROCESSING",
            )

            try:
                answer, elapsed = generate_response(prompt)

                Response.objects.create(
                    request=user_request,
                    recommendation=answer,
                    processing_time=elapsed,
                )

                user_request.status = "COMPLETED"
                user_request.save(update_fields=["status", "updated_at"])

                chat.save()  # обновит updated_at

            except Exception as exc:
                answer = f"Ошибка генерации: {exc}"

                user_request.status = "ERROR"
                user_request.save(update_fields=["status", "updated_at"])

    chats = Chat.objects.filter(user=user).order_by("-updated_at")
    messages = []

    if chat:
        requests = (
            UserRequest.objects.filter(chat=chat)
            .select_related("response")
            .order_by("created_at")
        )

        for req in requests:
            messages.append({
                "role": "user",
                "content": req.text,
                "created_at": req.created_at,
            })

            if hasattr(req, "response"):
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
            "prompt": prompt,
            "answer": answer,
            "elapsed": elapsed,
            "chat": chat,
            "chats": chats,
            "messages": messages,
        },
    )