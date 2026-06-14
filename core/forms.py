# core/forms.py

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model

from .models import Profile, UserSettings

User = get_user_model()


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")


class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['avatar', 'full_name']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['full_name'].required = True


class UserSettingsForm(forms.ModelForm):
    class Meta:
        model = UserSettings
        fields = ['theme', 'language']


# class FeedbackForm(forms.ModelForm):
#     class Meta:
#         model = Feedback
#         fields = ['feedback_type', 'subject', 'message']
#         widgets = {
#             'subject': forms.TextInput(attrs={'placeholder': 'Кратко опишите...'}),
#             'message': forms.Textarea(attrs={'rows': 6, 'placeholder': 'Подробное описание...'}),
        # }