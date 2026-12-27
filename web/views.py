"""Vistas de la aplicación web Fitness"""
import base64
import calendar
import logging
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.dispatch import receiver
from django.contrib.auth.signals import user_login_failed, user_logged_in, user_logged_out
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group, User
from datetime import date
from .models import Activity, Profile, Notification, Calendar, Friend, Message
from .forms import RegistroForm, ProfileForm, MessageForm
from .patrones import CalculadoraCardio, CalculadoraFuerza


logger = logging.getLogger(__name__)

class NoHayActividadesError(Exception):
    """Excepción lanzada cuando no hay actividades en la BD"""
    pass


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
            logger.info(f"Nuevo usuario registrado: {usuario.username}")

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
    """Vista de detalle de una actividad con calculo de rendimiento"""
    actividad = get_object_or_404(Activity, pk=pk)
    #Buscar registros del usuario para esta actividad
    registros = Calendar.objects.filter(id_user=request.user, id_activity=actividad)

    #Calcular rendimiento de los ultimos registros
    resumenes = []
    for reg in registros:
        if "distancia" in reg.meta:
            calc = CalculadoraCardio()
        else:
            calc = CalculadoraFuerza()
        resumenes.append(calc.calcular(reg))
    try:
        perfil = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        perfil = None

    total_notificaciones = Notification.objects.filter(id_user=request.user).count()
    contexto = {
        "perfil": perfil,
        "total_notificaciones": total_notificaciones,
        "actividad": actividad,
        "resumenes": resumenes,
    }
    return render(request, "activity_detail.html", contexto)

@login_required
def dashboard(request):
    """Vista principal que muestra un resumen completo al usuario"""
    logger.info(f"{request.user.username} accedió al dashboard")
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
            raise NoHayActividadesError("Aún no hay actividades registradas en tu cuenta.")
        return render(request, "dashboard.html", contexto)
    except NoHayActividadesError as e:
        contexto["error"] = str(e)
        return render(request, "dashboard.html", contexto)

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
def marcar_leida(request, notification_id):
    """Marca una notificacion como leida (la elimina)"""
    notification = get_object_or_404(Notification, id=notification_id, id_user=request.user)
    if request.method == "POST":
        notification.delete()
        return redirect("notificaciones")
    return redirect("notificaciones")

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
                logger.info(f"{request.user.username} actualizó su foto de perfil")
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
    """Devuelve la imagen de perfil del usuario decodificada de Base64."""
    perfil = get_object_or_404(Profile, user__id=user_id)
    if perfil.contenido_base64:
        contenido_bytes = base64.b64decode(perfil.contenido_base64)
        return HttpResponse(contenido_bytes, content_type=perfil.tipo_mime)
    return HttpResponse("No hay foto", status=404)

@login_required
def registrar_actividad(request):
    """Vista para que el usuario elija una actividad y registr sus datos"""
    try:
        perfil = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        perfil = None

    actividades = Activity.objects.all()
    contexto= {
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
        logger.info(f"{request.user.username} registró {actividad.name} el {fecha}")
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
        logger.info(f"{request.user.username} borró el registro {registro.id}")
        registro.delete()
        return redirect("activity_list")

    contexto = {
        "registro": registro,
    }
    return render(request, "confirmar_borrado.html", contexto)

@login_required
def editar_registro(request, registro_id):
    """Vista para editar un registro de actividad del usuario"""
    registro = get_object_or_404(Calendar, id=registro_id, id_user=request.user)
    if request.method == "POST":
        fecha = request.POST.get("date")
        if fecha:
            registro.date = fecha
            meta = {}
            for clave, valor in request.POST.items():
                if clave not in ["csrfmiddlewaretoken", "date"]:
                    meta[clave] = valor
            registro.meta = meta
            registro.save()
            logger.info(f"{request.user.username} editó el registro {registro.id}")
            return redirect("activity_list")
    campos = []
    for clave, etiqueta in (registro.id_activity.performance or {}).items():
        campos.append({
            "clave": clave,
            "etiqueta": etiqueta,
            "valor": registro.meta.get(clave, ""),
        })
    try:
        perfil = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        perfil = None

    contexto = {
        "registro": registro,
        "campos": campos,
        "perfil": perfil,
        "total_notificaciones": Notification.objects.filter(id_user=request.user).count(),
    }
    return render(request, "editar_registro.html", contexto)

@login_required
def amigos_view(request):
    """Vista para ver y añadir amigos"""
    amigos_relaciones = Friend.objects.filter(
        (Q(id_server=request.user) | Q(id_recipe=request.user)) & Q(estado="aceptada")
    )
    amigos = []
    for rel in amigos_relaciones:
        otro = rel.id_recipe if rel.id_server == request.user else rel.id_server
        amigos.append({"usuario": otro, "relacion_id": rel.id})
    solicitudes_pendientes = Friend.objects.filter(id_recipe=request.user, estado="pendiente")
    solicitudes_enviadas = Friend.objects.filter(id_server=request.user, estado="pendiente")
    #Lista de todos los usuarios excepto el propio y los que ya son amigos
    ids_amigos = set()
    for a in amigos_relaciones:
        ids_amigos.add(a.id_server_id)
        ids_amigos.add(a.id_recipe_id)
    for e in solicitudes_enviadas:
        ids_amigos.add(e.id_server_id)
        ids_amigos.add(e.id_recipe_id)
    for s in solicitudes_pendientes:
        ids_amigos.add(s.id_server_id)
        ids_amigos.add(s.id_recipe_id)

    q = request.GET.get("q", "").strip()
    if q:
        usuarios_disponibles = User.objects.filter(username__icontains=q).exclude(id=request.user.id).exclude(id__in=ids_amigos)
    else:
        usuarios_disponibles = User.objects.none()

    try:
        perfil = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        perfil = None

    contexto = {
        "amigos": amigos,
        "solicitudes": solicitudes_pendientes,
        "solicitudes_enviadas": solicitudes_enviadas,
        "usuarios_disponibles": usuarios_disponibles,
        "q": q,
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
            logger.info(f"{request.user.username} envió solicitud de amistad a {otro_usuario.username}")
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
        logger.info(f"{request.user.username} aceptó la solicitud de {solicitud.id_server.username}")
        return redirect("amigos")
    return render(request, "confirmar_aceptar_amigo.html", {"solicitud": solicitud})

@login_required
def rechazar_amigo(request, amigo_id):
    """Rechazar una solicitud de amistad"""
    solicitud = get_object_or_404(Friend, id=amigo_id, id_recipe=request.user, estado="pendiente")
    if request.method == "POST":
        solicitud.delete()
        logger.info(f"{request.user.username} rechazó la solicitud de {solicitud.id_server.username}")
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

@login_required
def chat_amigo(request, user_id):
    """Vista para ver y enviar mensajes con un amigo"""
    amigo = get_object_or_404(User, id=user_id)

    #Comprobar que son amigos aceptados
    son_amigos = Friend.objects.filter(
        (Q(id_server=request.user, id_recipe=amigo) | Q(id_server=amigo, id_recipe=request.user)) & Q(estado="aceptada")
    ).exists()
    if not son_amigos:
        return redirect("amigos")

    if request.method == "POST":
        form = MessageForm(request.POST)
        if form.is_valid():
            mensaje = form.save(commit=False)
            mensaje.sender = request.user
            mensaje.receiver = amigo
            mensaje.save()
            #Crear notificacion para el receptor
            Notification.objects.create(
                type=f"Nuevo mensaje de {request.user.username}",
                date=date.today(),
                id_user=amigo,
            )
            logger.info(f"{request.user.username} envió un mensaje a {amigo.username}")
            return redirect("chat_amigo", user_id=amigo.id)
    else:
        form = MessageForm()

    mensajes = Message.objects.filter(
        (Q(sender=request.user, receiver=amigo) | Q(sender=amigo, receiver=request.user))
    ).order_by("date")

    try:
        perfil = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        perfil = None

    contexto = {
        "amigo": amigo,
        "mensajes": mensajes,
        "form": form,
        "perfil": perfil,
        "total_notificaciones": Notification.objects.filter(id_user=request.user).count(),
    }
    return render(request, "chat.html", contexto)

@login_required
def ir_al_chat(request, notification_id, username):
    """Borra la notificacion y redirige al chat con el usuario"""
    notificacion = get_object_or_404(Notification, id=notification_id, id_user=request.user)
    amigo = get_object_or_404(User, username=username)
    if request.method == "POST":
        notificacion.delete()
    return redirect("chat_amigo", user_id=amigo.id)

@receiver(user_login_failed)
def log_login_fallido(sender, credentials, request, **kwargs):
    """Registra en el log los intentos fallidos de login"""
    username = credentials.get("username", "desconocido")
    logger.warning(f"Intento de login fallido para el usuario: {username}")

@receiver(user_logged_in)
def log_login_correcto(sender, request, user, **kwargs):
    """Registra en el log cuando un usuario inicia sesión correctamente"""
    logger.info(f"Usuario {user.username} inició sesión correctamente")

@receiver(user_logged_out)
def log_logout(sender, request, user, **kwargs):
    """Registra en el Log cuando un usuario cierra sesión"""
    if user:
        logger.info(f"Usuario {user.username} cerró sesión")