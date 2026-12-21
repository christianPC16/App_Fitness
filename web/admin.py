"""Configuración del panel de administración de Django para la app web"""
from django.contrib import admin
from .models import Profile, Notification, Activity, Calendar, Friend

#Registro de los modelos para gestionarlos desde el panel
admin.site.register(Profile)
admin.site.register(Notification)
admin.site.register(Activity)
admin.site.register(Calendar)
admin.site.register(Friend)