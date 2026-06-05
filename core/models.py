from django.contrib.auth.models import User
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile",
        verbose_name="Пользователь",
    )
    avatar = models.ImageField(
        "Аватар",
        upload_to="avatars/",
        blank=True,
        null=True,
    )
    full_name = models.CharField(
        "Полное имя",
        max_length=255,
        blank=True,
    )
    email = models.EmailField(
        "Email",
        blank=True,
    )
    is_completed = models.BooleanField(
        "Профиль заполнен",
        default=False,
    )
    created_at = models.DateTimeField(
        "Создан",
        auto_now_add=True,
    )
    updated_at = models.DateTimeField(
        "Обновлён",
        auto_now=True,
    )

    class Meta:
        verbose_name = "Профиль"
        verbose_name_plural = "Профили"
        ordering = ["user__username"]

    def __str__(self):
        return self.full_name or self.user.username

class UserSettings(models.Model):
    THEME_CHOICES = [
        ("system", "Системная"),
        ("light", "Светлая"),
        ("dark", "Тёмная"),
        ("standard", "Стандартная (фиолетовая)"),   # текущая тема
        ("premium", "Премиум (золотая)"),           # будет доступна при подписке
    ]

    LANGUAGE_CHOICES = [
        ("ru", "Русский"),
        ("en", "English"),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="settings",
        verbose_name="Пользователь",
    )

    theme = models.CharField(
        "Тема интерфейса",
        max_length=20,
        choices=THEME_CHOICES,
        default="standard",          # по умолчанию — стандартная фиолетовая
    )

    language = models.CharField(
        "Язык интерфейса",
        max_length=10,
        choices=LANGUAGE_CHOICES,
        default="ru",
    )

    created_at = models.DateTimeField("Создано", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)

    class Meta:
        verbose_name = "Настройки пользователя"
        verbose_name_plural = "Настройки пользователей"

    def __str__(self):
        return f"Настройки {self.user.username}"

class Chat(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="chats",
        verbose_name="Пользователь",
    )
    title = models.CharField(
        "Название",
        max_length=255,
        default="Новый чат",
    )
    created_at = models.DateTimeField(
        "Создан",
        auto_now_add=True,
    )
    updated_at = models.DateTimeField(
        "Обновлён",
        auto_now=True,
    )

    class Meta:
        verbose_name = "Чат"
        verbose_name_plural = "Чаты"
        ordering = ["-updated_at"]

    def __str__(self):
        return self.title


class Category(models.Model):
    name = models.CharField(
        "Название",
        max_length=100,
        unique=True,
    )
    description = models.TextField(
        "Описание",
        blank=True,
    )

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        ordering = ["name"]

    def __str__(self):
        return self.name


class UserRequest(models.Model):
    STATUS_CHOICES = [
        ("NEW", "Новый"),
        ("PROCESSING", "Обрабатывается"),
        ("COMPLETED", "Завершён"),
        ("ERROR", "Ошибка"),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="requests",
        verbose_name="Пользователь",
    )

    chat = models.ForeignKey(
        Chat,
        on_delete=models.CASCADE,
        related_name="requests",
        verbose_name="Чат",
    )

    text = models.TextField(
        "Текст запроса",
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="requests",
        verbose_name="Категория",
    )

    status = models.CharField(
        "Статус",
        max_length=20,
        choices=STATUS_CHOICES,
        default="NEW",
    )

    created_at = models.DateTimeField(
        "Создан",
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        "Обновлён",
        auto_now=True,
    )

    class Meta:
        verbose_name = "Запрос"
        verbose_name_plural = "Запросы"
        ordering = ["created_at"]

    def __str__(self):
        return f"Запрос #{self.id}"


class Response(models.Model):
    request = models.OneToOneField(
        UserRequest,
        on_delete=models.CASCADE,
        related_name="response",
        verbose_name="Запрос",
    )

    recommendation = models.TextField(
        "Рекомендация",
    )

    model_name = models.CharField(
        "Модель",
        max_length=100,
        default="qwen3:8b",
    )

    processing_time = models.FloatField(
        "Время обработки (сек.)",
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(
        "Создан",
        auto_now_add=True,
    )

    class Meta:
        verbose_name = "Ответ"
        verbose_name_plural = "Ответы"
        ordering = ["created_at"]

    def __str__(self):
        return f"Ответ на запрос #{self.request_id}"

class Feedback(models.Model):
    TYPE_CHOICES = [
        ('bug', 'Ошибка'),
        ('feature', 'Предложение'),
        ('question', 'Вопрос'),
        ('other', 'Другое'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='feedbacks')
    subject = models.CharField("Тема", max_length=255)
    message = models.TextField("Сообщение")
    feedback_type = models.CharField("Тип", max_length=20, choices=TYPE_CHOICES, default='bug')
    created_at = models.DateTimeField(auto_now_add=True)
    is_processed = models.BooleanField("Обработано", default=False)

    class Meta:
        verbose_name = "Обратная связь"
        verbose_name_plural = "Обратная связь"
        ordering = ['-created_at']

    def __str__(self):
        return f"#{self.id} {self.subject[:50]}"

class Log(models.Model):
    LEVEL_CHOICES = [
        ("INFO", "INFO"),
        ("WARNING", "WARNING"),
        ("ERROR", "ERROR"),
    ]

    level = models.CharField(
        "Уровень",
        max_length=10,
        choices=LEVEL_CHOICES,
        default="INFO",
    )

    message = models.TextField(
        "Сообщение",
    )

    created_at = models.DateTimeField(
        "Создан",
        auto_now_add=True,
    )

    class Meta:
        verbose_name = "Журнал"
        verbose_name_plural = "Журнал событий"
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.level}] {self.created_at:%Y-%m-%d %H:%M:%S}"