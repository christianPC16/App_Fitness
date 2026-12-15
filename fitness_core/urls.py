from django.contrib import admin
from django.urls import path
from web import views
from django.contrib.auth.views import LoginView, LogoutView

urlpatterns = [
    path('admin/', admin.site.urls),

    #publicas
    path("", views.vista_landing, name="landing"),
    path("login/", LoginView.as_view(template_name="login.html"), name="login"),
    path("registro/", views.vista_registro, name="registro"),
    path("logout/", LogoutView.as_view(next_page="landing"), name="logout"),

    #privadas
    path("dashboard/", views.dashboard, name="dashboard"),
    path("actividades/", views.vista_lista_actividades, name="activity_list"),
    path("actividades/<uuid:pk>/", views.vista_detalle_actividad, name="activity_detail"),
    path("actividades/nueva/", views.activity_create, name="activity_create"),
    path("actividades/<uuid:id_activity>/imagen/", views.vista_mostrar_imagen, name="activity_imagen"),
    path("perfil/", views.perfil_view, name="perfil"),
    path("perfil/editar/", views.editar_perfil, name="editar_perfil"),
    path("perfil<int:user_id>/foto/", views.vista_foto_perfil, name="perfil_foto"),
    path("notificaciones/", views.notificaciones_view, name="notificaciones"),
]
