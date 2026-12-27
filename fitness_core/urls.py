"""Configuración de rutas de la aplicación Fitness"""
from django.contrib import admin
from django.urls import path
from web import views
from web.forms import LoginForm
from django.contrib.auth.views import LoginView, LogoutView

urlpatterns = [
    path('admin/', admin.site.urls),

    #publicas
    path("", views.vista_landing, name="landing"),
    path("login/", LoginView.as_view(template_name="login.html", authentication_form=LoginForm), name="login"),
    path("registro/", views.vista_registro, name="registro"),
    path("logout/", LogoutView.as_view(next_page="landing"), name="logout"),

    #privadas
    path("dashboard/", views.dashboard, name="dashboard"),
    path("actividades/", views.vista_lista_actividades, name="activity_list"),
    path("actividades/<uuid:pk>/", views.vista_detalle_actividad, name="activity_detail"),
    path("actividades/registrar/", views.registrar_actividad, name="registrar_actividad"),
    path("actividades/registrar/<uuid:actividad_id>/", views.registrar_detalle, name="registrar_detalle"),
    path("actividades/registro/<uuid:registro_id>/borrar/", views.borrar_registro, name="borrar_registro"),
    path("actividades/registro/<uuid:registro_id>/editar/", views.editar_registro, name="editar_registro"),
    path("perfil/", views.perfil_view, name="perfil"),
    path("perfil/editar/", views.editar_perfil, name="editar_perfil"),
    path("perfil/<int:user_id>/foto/", views.vista_foto_perfil, name="perfil_foto"),
    path("notificaciones/", views.notificaciones_view, name="notificaciones"),
    path("notificaciones/<uuid:notification_id>/leer/", views.marcar_leida, name="marcar_leida"),
    path("notificaciones/<uuid:notification_id>/chat/<str:username>/", views.ir_al_chat, name="ir_al_chat"),
    path("amigos/", views.amigos_view, name="amigos"),
    path("amigos/<int:user_id>/añadir/", views.añadir_amigo, name="añadir_amigo"),
    path("amigos/<uuid:amigo_id>/aceptar/", views.aceptar_amigo, name="aceptar_amigo"),
    path("amigos/<uuid:amigo_id>/rechazar/", views.rechazar_amigo, name="rechazar_amigo"),
    path("amigos/<uuid:amigo_id>/borrar/", views.borrar_amigo, name="borrar_amigo"),
    path("amigos/<int:user_id>/chat/", views.chat_amigo, name="chat_amigo"),
]
