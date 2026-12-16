import base64
import calendar
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.models import Group, User
from django.urls import reverse_lazy
from django.views.generic import TemplateView
from datetime import date

from .models import Activity, Profile, Notification, Calendar, Friend
from .forms import RegistroForm, ProfileForm,RegistroActividadForm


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
    registros = Calendar.objects.filter(id_user=request.user).order_by("-date")
    total_notificaciones = Notification.objects.filter(id_user=request.user).count()
    contexto = {
        "perfil": perfil,
        "total_notificaciones": total_notificaciones,
        "registros": registros,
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
    
    registros = Calendar.objects.filter(id_user=request.user).order_by("-date")
    total_registros = registros.count()

    amigos = Friend.objects.filter(
        (Q(id_server=request.user) | Q(id_recipe=request.user)) & Q(estado="aceptada")
    )
    #Calendario del mes actual
    hoy = date.today()
    anio = hoy.year
    mes = hoy.month
    cal_semana = calendar.monthcalendar(anio, mes)
    nombre_mes = calendar.month_name[mes]
    dias_con_ejercicio = list(
        Calendar.objects.filter(
            id_user=request.user, date__year=anio, date__month=mes
        ).values_list("date__day", flat=True)
    )
    contexto = {
        "perfil": perfil,
        "notificaciones": notificaciones,
        "total_notificaciones": total_notificaciones,
        "registros": registros,
        "total_registros": total_registros,
        "amigos": amigos,
        "cal_semana": cal_semana,
        "nombre_mes": nombre_mes,
        "anio": anio,
        "dias_con_ejercicio": dias_con_ejercicio
    }
    try:
        if not registros.exists():
            raise NoHayActividadesError("Aún no hasy actividades registradas en tu cuenta.")
        return render(request, "dashboard.html", contexto)
    except NoHayActividadesError as e:
        contexto["error"] = str(e)
        return render(request, "dashboard.html", contexto)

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

@login_required
def registrar_actividad(request):
    """Vista para que el usuario elija una actividad y registr sus datos"""
    if request.method == "POST":
        form = RegistroActividadForm(request.POST)
        if form.is_valid():
            registro = form.save(commit=False)
            registro.id_user = request.user

            meta = {}
            for clave, valor in request.POST.items():
                if clave not in ["csrfmiddlewaretoken", "date", "id_activity"]:
                    meta[clave] = valor
            registro.meta = meta
            registro.save()
            return redirect("dashboard")
    else:
        form = RegistroActividadForm()

    try:
        perfil = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        perfil = None

    actividades = Activity.objects.all()
    contexto= {
        "form": form,
        "perfil": perfil,
        "total_notificaciones": Notification.objects.filter(id_user=request.user).count(),
        "actividades": actividades,
    }
    return  render(request, "registrar_actividad.html", contexto)

@login_required
def registrar_detalle(request, actividad_id):
    """Vista para rellenar los datos de una actividad concreta"""
    actividad = get_object_or_404(Activity, id=actividad_id)

    if request.method == "POST":
      fecha = request.POST.get("date")
      if fecha:
        meta = {}
        for clave, valor in request.POST.items():
            if clave not in ["csrfmiddlewaretoken", "date", "id_activity"]:
                meta[clave] = valor
        Calendar.objects.create(
            date=fecha,
            id_activity=actividad,
            id_user=request.user,
            meta=meta,
        )
        return redirect("dashboard")

    campos = []
    for clave, etiqueta in (actividad.performance or {}).items():
        campos.append({"clave": clave, "etiqueta": etiqueta})

    try:
        perfil = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        perfil = None

    contexto = {
        "actividad": actividad,
        "campos": campos,
        "perfil": perfil,
        "total_notificaciones": Notification.objects.filter(id_user=request.user).count(),
    }
    return render(request, "registrar_detalle_actividad.html", contexto)

@login_required
def borrar_registro(request, registro_id):
    """Vista para borrar un registro de actividad del usuario"""
    registro = get_object_or_404(Calendar, id=registro_id, id_user=request.user)

    if request.method == "POST":
        registro.delete()
        return redirect("activity_list")

    contexto = {
        "registro": registro,
    }
    return render(request, "confirmar_borrado.html", contexto)

@login_required
def amigos_view(request):
    """Vista para ver y añadir amigos"""
    amigos = Friend.objects.filter(
        (Q(id_server=request.user) | Q(id_recipe=request.user)) & Q(estado="aceptada")
    )
    solicitudes_pendientes = Friend.objects.filter(id_recipe=request.user, estado="pendiente")
    solicitudes_enviadas = Friend.objects.filter(id_server=request.user, estado="pendiente")
    #Lista de todos los usuarios excepto el propio y los que ya son amigos
    ids_amigos = set()
    for a in amigos:
        ids_amigos.add(a.id_server_id)
        ids_amigos.add(a.id_recipe_id)
    for s in solicitudes_pendientes:
        ids_amigos.add(s.id_server_id)
        ids_amigos.add(s.id_recipe_id)

    usuarios_disponibles = User.objects.exclude(id=request.user.id).exclude(id__in=ids_amigos)

    try:
        perfil = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        perfil = None

    contexto = {
        "amigos": amigos,
        "solicitudes": solicitudes_pendientes,
        "solicitudes_enviadas": solicitudes_enviadas,
        "usuarios_disponibles": usuarios_disponibles,
        "perfil": perfil,
        "total_notificaciones": Notification.objects.filter(id_user=request.user).count(),
    }
    return render(request, "amigos.html", contexto)

@login_required
def añadir_amigo(request, user_id):
    """Vista para añadir un amigo"""
    otro_usuario = get_object_or_404(User, id=user_id)

    if request.method == "POST":
        #Evitar dupplicados
        existe = Friend.objects.filter(
            Q(id_server=request.user, id_recipe=otro_usuario) |
            Q(id_server=otro_usuario, id_recipe=request.user)
        ).exists()

        if not existe:
            Friend.objects.create(id_server=request.user, id_recipe=otro_usuario, estado="pendiente")
            #Crear notificacion para el otro usuario
            Notification.objects.create(
                type=f"Solicitud de amistad de {request.user.username}",
                date=date.today(),
                id_user=otro_usuario,
            )
        return redirect("amigos")

    contexto = {
        "otro_usuario": otro_usuario,
    }
    return render(request, "confirmar_amigo.html", contexto)

@login_required
def aceptar_amigo(request, amigo_id):
    """Aceptar una solicitud de amistad"""
    solicitud = get_object_or_404(Friend, id=amigo_id, id_recipe=request.user, estado="pendiente")
    if request.method == "POST":
        solicitud.estado = "aceptada"
        solicitud.save()
        return redirect("amigos")
    return render(request, "confirmar_aceptar_amigo.html", {"solicitud": solicitud})

@login_required
def rechazar_amigo(request, amigo_id):
    """Rechazar una solicitud de amistad"""
    solicitud = get_object_or_404(Friend, id=amigo_id, id_recipe=request.user, estado="pendiente")
    if request.methd == "POST":
        solicitud.delete()
        return redirect("amigos")
    return render(request, "confirmar_rechazar_amigo.html", {"solicitud": solicitud})

@login_required
def borrar_amigo(request, amigo_id):
    """Vista para borrar un amigo"""
    amigo = get_object_or_404(Friend, id=amigo_id)

    if request.method == "POST":
        amigo.delete()
        return redirect("amigos")
    contexto = {
         "amigo": amigo,
     }
    return render(request, "confirmar_borrar_amigo.html", contexto)