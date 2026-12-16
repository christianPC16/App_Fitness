from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Activity, Profile, Calendar

class RegistroForm(UserCreationForm):
    email= forms.EmailField(label="Correo electrónico", required=True)
    first_name = forms.CharField(label="Nombre", max_length=50, required=False)
    last_name = forms.CharField(label="Apellidos", max_length=50, required=False)

    class Meta:
        model = User
        fields = ["username", "email", "first_name", "last_name"]

class ProfileForm(forms.ModelForm):
    archivo = forms.FileField(label="Subir foto de perfil", required=False)

    class Meta:
        model = Profile
        fields = []

class RegistroActividadForm(forms.ModelForm):
    class Meta:
        model = Calendar
        fields = ["date", "id_activity"]