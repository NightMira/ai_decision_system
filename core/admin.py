from django.contrib import admin

from .models import (
    Category,
    Chat,
    Log,
    Response,
    UserRequest,
    UserSettings,
)

admin.site.register(UserSettings)

@admin.register(Chat)
class ChatAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "user",
        "updated_at",
        "created_at",
    )
    search_fields = (
        "title",
        "user__username",
    )
    list_filter = (
        "created_at",
        "updated_at",
    )
    ordering = ("-updated_at",)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
    )
    search_fields = (
        "name",
    )


@admin.register(UserRequest)
class UserRequestAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "chat",
        "status",
        "created_at",
    )
    search_fields = (
        "text",
        "user__username",
        "chat__title",
    )
    list_filter = (
        "status",
        "created_at",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )


@admin.register(Response)
class ResponseAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "request",
        "model_name",
        "processing_time",
        "created_at",
    )
    search_fields = (
        "recommendation",
        "model_name",
    )
    readonly_fields = (
        "created_at",
    )


@admin.register(Log)
class LogAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "level",
        "created_at",
    )
    search_fields = (
        "message",
    )
    list_filter = (
        "level",
        "created_at",
    )
    readonly_fields = (
        "created_at",
    )