from django.contrib import admin
from django.urls import path
from web import views
from django.contrib.auth.views import LoginView, LogoutView

urlpatterns = [
    path('admin/', admin.site.urls),

    #publicas
    path("", views.LandingPageView.as_view(), name="landing"),
    path("login/", LoginView.as_view(template_name="login.html"), name="login"),
    path("registro/", views.RegistroView.as_view(), name="registro"),
    path("logout/", LogoutView.as_view(next_page="landing"), name="logout"),

    #privadas
    path("dashboard/", views.dashboard, name="dashboard"),
    path("actividades/", views.ActivityListView.as_view(), name="activity_list"),
    path("actividades/<uuid:pk>/", views.ActivityDetailView.as_view(), name="activity_detail"),
    path("actividades/nueva/", views.ActivityCreateView.as_view(), name="activity_create"),
]
