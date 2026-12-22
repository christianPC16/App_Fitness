"""Formularios de la aplicación web fitness"""
from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import Profile, Activity, Message

class RegistroForm(UserCreationForm):
    """Formulario de registro de nuevos usuarios con nombre, apellidos y correo"""
    email= forms.EmailField(label="Correo electrónico", required=True, widget=forms.EmailInput(attrs={"placeholder": "correo@ejemplo.com"}))
    first_name = forms.CharField(label="Nombre", max_length=50, required=False, widget=forms.TextInput(attrs={"placeholder": "Tu nombre"}))
    last_name = forms.CharField(label="Apellidos", max_length=50, required=False, widget=forms.TextInput(attrs={"placeholder": "Tus apellidos"}))

    class Meta:
        model = User
        fields = ["username", "email", "first_name", "last_name"]
        widgets = {
            "username": forms.TextInput(attrs={"placeholder": "Elige un nombre de usuario"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        #Placeholders contraseñas
        self.fields["password1"].widget.attrs["placeholder"] = "Introduce una contraseña"
        self.fields["password2"].widget.attrs["placeholder"] = "Repite la contraseña"
        #Quita los textos de ayuda que salen siempre
        self.fields["username"].help_text = ""
        self.fields["password1"].help_text = ""
        self.fields["password2"].help_text = ""

class ProfileForm(forms.ModelForm):
    """Formulario para subir o actualizar la foto de perfil del usuario"""
    archivo = forms.FileField(label="Subir foto de perfil", required=False)

    class Meta:
        model = Profile
        fields = []

class LoginForm(AuthenticationForm):
    """Formulario de inicio de sesion con placeholders"""
    username = forms.CharField(
        widget=forms.TextInput(attrs={"placeholder": "Tu nombre de usuario"})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder": "Tu contraseña"})
    )

class ActivityAdminForm(forms.ModelForm):
    """Formulario personalizado para el admin que permite subir una imagen"""
    archivo = forms.FileField(label="Imagen de la actividad", required=False)

    class Meta:
        model = Activity
        fields = ["name", "description", "performance"]

class MessageForm(forms.ModelForm):
    """Formulario para enviar un mensaje"""
    class Meta:
        model = Message
        fields = ["content"]
        widgets = {
            "content": forms.Textarea(attrs={"placeholder": "Escribe tu mensaje...", "rows": 3}),
        }