from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import (
	ProfileSetupForm,
	RegisterForm,
)
from .models import (
	Chat,
	Log,
	Profile,
	Response,
	UserRequest,
	UserSettings,
)
from .services.ai_service import (
	generate_chat_title,
	generate_response,
)


@login_required
def search_messages(request):
    query = request.GET.get("q", "").strip()

    if not query:
        return JsonResponse({"results": []})

    results = []

    requests = (
        UserRequest.objects.filter(
            chat__user=request.user,
            text__icontains=query,
        )
        .select_related("chat")
        .order_by("-created_at")[:5]
    )

    responses = (
        Response.objects.filter(
            request__chat__user=request.user,
            recommendation__icontains=query,
        )
        .select_related("request__chat")
        .order_by("-created_at")[:5]
    )

    for item in requests:

        snippet = item.text

        results.append({
            "chat_id": item.chat.id,
            "message_id": f"user-{item.id}",
            "title": item.chat.title,
            "snippet": snippet[:140],
            "created_at": item.created_at.timestamp(),
        })

    for item in responses:

        snippet = item.recommendation

        results.append({
            "chat_id": item.request.chat.id,
            "message_id": f"assistant-{item.id}",
            "title": item.request.chat.title,
            "snippet": snippet[:140],
            "created_at": item.created_at.timestamp(),
        })

    results.sort(
        key=lambda x: x["created_at"],
        reverse=True,
    )

    for item in results:
        item.pop("created_at")

    return JsonResponse({
        "results": results[:10]
    })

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

	return redirect(
		request.META.get("HTTP_REFERER", "chat_list")
	)


@login_required
def chat_view(request, chat_id=None, **kwargs):
	user = request.user

	chat_id = (
		chat_id
		or request.POST.get("chat_id")
		or request.GET.get("chat")
	)

	chat = None

	if chat_id:
		chat = get_object_or_404(
			Chat,
			id=chat_id,
			user=user,
		)

	if request.method == "POST":
		prompt = request.POST.get("prompt", "").strip()

		if prompt:
			if chat is None:
				chat = Chat.objects.create(
					user=user,
					title="Новый чат",
				)

				try:
					generated_title = generate_chat_title(prompt)

					chat.title = generated_title
					chat.save(update_fields=["title"])

				except Exception:
					pass

			user_request = UserRequest.objects.create(
				user=user,
				chat=chat,
				text=prompt,
				status="PROCESSING",
			)

			try:
				answer = generate_response(prompt)

				Response.objects.create(
					request=user_request,
					recommendation=answer,
				)

				user_request.status = "COMPLETED"

				user_request.save(
					update_fields=[
						"status",
						"updated_at",
					]
				)

			except Exception as error:
				error_message = str(error)

				Log.objects.create(
					level="ERROR",
					message=error_message,
				)

				Response.objects.create(
					request=user_request,
					recommendation=(
						"Произошла ошибка при генерации ответа.\n"
						"Проверьте работу Ollama и модели."
					),
				)

				user_request.status = "ERROR"

				user_request.save(
					update_fields=[
						"status",
						"updated_at",
					]
				)

			chat.save()

			return redirect(f"/?chat={chat.id}")

	chats = Chat.objects.filter(
		user=user,
	).order_by("-updated_at")

	messages = []

	if chat:
		requests = (
			UserRequest.objects.filter(chat=chat)
			.select_related("response")
			.order_by("created_at")
		)

		for req in requests:
			messages.append(
				{
					"id": f"user-{req.id}",
					"role": "user",
					"content": req.text,
					"created_at": req.created_at,
				}
			)

			if hasattr(req, "response"):
				messages.append(
					{
						"id": f"assistant-{req.response.id}",
						"role": "assistant",
						"content": req.response.recommendation,
						"created_at": req.response.created_at,
						"elapsed": req.response.processing_time,
					}
				)

	return render(
		request,
		"chat.html",
		{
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

			if (
				profile.email
				and request.user.email != profile.email
			):
				request.user.email = profile.email

				request.user.save(
					update_fields=["email"]
				)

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