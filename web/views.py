import base64
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.models import Group
from django.urls import reverse_lazy
from django.views.generic import TemplateView

from .models import Activity, Profile, Notification, Calendar, Friend
from .forms import ActivityForm, RegistroForm, ProfileForm


class NoHayActividadesError(Exception):
    pass
"""Excepción lanzada cuando no hay actividades en la BD"""

#Vistas públicas

def vista_landing(request):
    """Vista que muestra la pagina de bienvenida"""
    return render(request, "landing.html")

def vista_registro(request):
    """Vista para que los nuevos ususarios se registren"""
    if request.method =="POST":
        form = RegistroForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            Profile.objects.create(user=usuario)
            #Añadir el usuario al grupo de clientes
            grupo, _ = Group.objects.get_or_create(name="clientes")
            usuario.groups.add(grupo)
            
            return redirect("login")
    else:
        form = RegistroForm()
    return render(request, "registro.html", {"form": form})
#Vistas privadas

@login_required
def vista_lista_actividades(request):
    """Vista de listado de todas las actividades"""
    try:
        perfil = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        perfil = None
    actividades = Activity.objects.all()
    total_notificaciones = Notification.objects.filter(id_user=request.user).count()
    contexto = {
        "perfil": perfil,
        "total_notificaciones": total_notificaciones,
        "actividades": actividades,
    }
    return render(request, "activity_list.html", contexto)

@login_required
def vista_detalle_actividad(request, pk):
    """Vista de detalle de una actividad"""
    actividad = get_object_or_404(Activity, pk=pk)
    try:
        perfil = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        perfil = None
    total_notificaciones = Notification.objects.filter(id_user=request.user).count()
    contexto = {
        "perfil": perfil,
        "total_notificaciones": total_notificaciones,
        "actividad": actividad,
    }
    return render(request, "activity_detail.html", contexto)

@login_required
def dashboard(request):
    """Vista principal que muestra un resumen completo al usuario"""
    #Perfil del usuario, si no existe lo creamos o passamos
    try:
        perfil = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        perfil = None
    #Notificaciones del usuario
    notificaciones = Notification.objects.filter(id_user=request.user).order_by("-date")
    total_notificaciones = notificaciones.count()
    actividades = Activity.objects.all()
    total_actividades = actividades.count()
    calendarios = Calendar.objects.filter(id_user=request.user).order_by("date")
    amigos = Friend.objects.filter(
        Q(id_server=request.user) | Q(id_recipe=request.user)
    )

    contexto = {
        "perfil": perfil,
        "notificaciones": notificaciones,
        "total_notificaciones": total_notificaciones,
        "actividades": actividades,
        "total_actividades": total_actividades,
        "calendarios": calendarios,
        "amigos": amigos,
    }
    try:
        if not actividades.exists():
            raise NoHayActividadesError("Aún no hasy actividades registradas en tu cuenta.")
        return render(request, "dashboard.html", contexto)
    except NoHayActividadesError as e:
        contexto["error"] = str(e)
        return render(request, "dashboard.html", contexto)


@login_required
def activity_create(request):
    """Vista para crear una actividad subiendo una imagen en Base 64"""
    if request.method == "POST":
        form = ActivityForm(request.POST, request.FILES)
        if form.is_valid():
            instancia = form.save(commit=False)

            archivo_subido = request.FILES.get("archivo")
            if archivo_subido:
                """convertir a base 64"""
                bytes_archivo = archivo_subido.read()
                base64_str = base64.b64encode(bytes_archivo).decode("utf-8")

                instancia.contenido_base64 = base64_str
                instancia.tipo_mime = archivo_subido.content_type

            instancia.save()
            return redirect("dashboard")
    else:
        form = ActivityForm()

    try:
        perfil = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        perfil = None

    contexto = {
        "form": form,
        "perfil": perfil,
        "total_notificaciones": Notification.objects.filter(id_user=request.user).count()
    }
    return render(request, "activity_form.html", contexto)

def vista_mostrar_imagen(request, id_activity):
    """Decodifica el base64 y devuelve la imagen como respuesta HTTP"""
    actividad = get_object_or_404(Activity, id=id_activity)
    if actividad.contenido_base64:
        contenido_bytes = base64.b64decode(actividad.contenido_base64)
        return HttpResponse(contenido_bytes, content_type=actividad.tipo_mime)
    else:
        return HttpResponse("No hay imagen disponible", status=404)

@login_required
def perfil_view(request):
    """Vista para mostrar la info del perfil del usuario"""
    try:
        perfil = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        perfil = None
    #Contador de notificaciones
    total_notificaciones = Notification.objects.filter(id_user=request.user).count()

    contexto = {
        "perfil": perfil,
        "total_notificaciones": total_notificaciones,
    }
    return render(request, "perfil.html", contexto)

@login_required
def notificaciones_view(request):
    """Vista para mostrar todas las notificaciones del usuario"""
    notificaciones = Notification.objects.filter(id_user=request.user).order_by("-date")
    total_notificaciones = notificaciones.count()

    contexto = {
        "notificaciones": notificaciones,
        "total_notificaciones": total_notificaciones,
    }
    return render(request, "notificaciones.html", contexto)

@login_required
def editar_perfil(request):
    """Vista para subir o actualizar la foto de perdil"""
    try:
        perfil = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        perfil = Profile.objects.create(user=request.user)

    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES)
        if form.is_valid():
            archivo = request.FILES.get("archivo")
            if archivo:
                bytes_archivo = archivo.read()
                base64_str = base64.b64encode(bytes_archivo).decode("utf-8")
                perfil.contenido_base64 = base64_str
                perfil.tipo_mime = archivo.content_type
                perfil.save()
            return redirect("perfil")
    else:
        form = ProfileForm()

    contexto = {
        "form": form,
        "perfil": perfil,
        "total_notificaciones": Notification.objects.filter(id_user=request.user).count(),
    }
    return render(request, "editar_perfil.html", contexto)

def vista_foto_perfil(request, user_id):
    perfil = get_object_or_404(Profile, user__id=user_id)
    if perfil.contenido_base64:
        contenido_bytes = base64.b64decode(perfil.contenido_base64)
        return HttpResponse(contenido_bytes, content_type=perfil.tipo_mime)
    return HttpResponse("No hay foto", status=404)