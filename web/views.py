from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.contrib.auth import logout
from .models import Activity


class NoHayActividadesError(Exception):
    pass
"""Excepción lanzada cuando no hay actividades en la BD"""

@login_required
def inicio(request):
    try:
        actividades = Activity.objects.all()

        if not actividades.exists():
            raise NoHayActividadesError("Aun no hay actividades registradas en tu cuenta")

        return render(request, "inicio.html", {"actividades": actividades})
    except NoHayActividadesError as e:
        return render(request, "inicio.html", {"error": str(e)})

def logout_view(request):
    logout(request)
    return redirect("login")