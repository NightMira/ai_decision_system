from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model

from .models import Profile, UserSettings, Feedback

User = get_user_model()

class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        required=False,
        label="Email",
        widget=forms.EmailInput(attrs={
            "class": "form-control",
            "placeholder": "Введите email"
        })
    )

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        placeholders = {
            "username": "Имя пользователя",
            "password1": "Пароль",
            "password2": "Подтверждение пароля",
        }

        for field_name, field in self.fields.items():
            field.widget.attrs.update({
                "class": "form-control",
                "placeholder": placeholders.get(field_name, field.label),
            })

class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = [
            "avatar",
            "full_name",
            "email",
        ]
        widgets = {
            "full_name": forms.TextInput(
                attrs={
                    "placeholder": "Иван Иванов",
                }
            ),
            "email": forms.EmailInput(
                attrs={
                    "placeholder": "user@example.com",
                }
            ),
        }

    def save(self, commit=True):
        profile = super().save(commit=False)

        profile.is_completed = any(
            [
                profile.full_name,
                profile.email,
                bool(profile.avatar),
            ]
        )

        if commit:
            profile.save()

        return profile
    
class UserSettingsForm(forms.ModelForm):
    class Meta:
        model = UserSettings
        fields = [
            "theme",
            "language",
        ]

class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['feedback_type', 'subject', 'message']
        widgets = {
            'subject': forms.TextInput(attrs={
                'placeholder': 'Кратко опишите проблему или предложение'
            }),
            'message': forms.Textarea(attrs={
                'rows': 6,
                'placeholder': 'Подробно опишите вашу ситуацию...'
            }),
        }