from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import Profile

User = get_user_model()


class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("username", "email")
        labels = {"username": "İstifadəçi adı", "email": "E-poçt"}
        help_texts = {"username": ""}
        error_messages = {
            "username": {"unique": "Bu istifadəçi adı artıq istifadə olunur."},
            "email": {"invalid": "Düzgün e-poçt ünvanı daxil edin."},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].label = "Şifrə"
        self.fields["password2"].label = "Şifrənin təkrarı"
        self.fields["password1"].help_text = "Ən azı 8 simvol istifadə edin."
        self.fields["password2"].help_text = ""
        self.fields["password2"].error_messages["password_mismatch"] = "Şifrələr uyğun gəlmir."


class LoginForm(AuthenticationForm):
    username = forms.CharField(label="İstifadəçi adı")
    password = forms.CharField(label="Şifrə", strip=False, widget=forms.PasswordInput)
    error_messages = {
        "invalid_login": "İstifadəçi adı və ya şifrə yanlışdır.",
        "inactive": "Bu hesab aktiv deyil.",
    }


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")
        labels = {
            "first_name": "Ad",
            "last_name": "Soyad",
            "email": "E-poçt",
        }


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("avatar", "bio", "github_url", "linkedin_url", "website_url")
        widgets = {"bio": forms.Textarea(attrs={"rows": 5})}
