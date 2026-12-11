from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView, ListView, DetailView

from .models import Activity


class NoHayActividadesError(Exception):
    pass
"""Excepción lanzada cuando no hay actividades en la BD"""

#Vistas públicas

class LandingPageView(TemplateView):
    """Vista pública que muestra la página de bienvenida"""
    template_name = "landing.html"

class RegistroView(CreateView):
    """Vista para que los nuevos usuarios se registren"""
    form_class = UserCreationForm
    template_name = "registro.html"
    success_url = reverse_lazy("login")

#Vistas privadas

@login_required
def dashboard(request):
    """Vista principal que muestra un resumen al usuario"""
    actividades = Activity.objects.all()
    total_actividades = actividades.count()

    contexto = {
        "actividades": actividades,
        "total_actividades": total_actividades,
    }
    return render(request, "dashboard.html", contexto)

class ActivityListView(ListView):
    """Vista basada en clases para listar todas las actividades"""
    model = Activity
    template_name = "activity_list.html"
    context_object_name = "actividades"

class ActivityDetailView(DetailView):
    """Vista para ver los detalles de una actividad especifica"""
    model = Activity
    template_name = "activity_detail.html"
    context_object_name = "actividad"

class ActivityCreateView(CreateView):
    """Vista para crear una nueva actividad desde la web"""
    model = Activity
    template_name = "activity_form.html"
    fields = ["name", "description", "photo"]
    success_url = reverse_lazy("dashboard")