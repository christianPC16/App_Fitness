"""Configuración del panel de administración de Django para la app web"""
import base64
from django.contrib import admin
from .models import Profile, Notification, Activity, Calendar, Friend, Message
from .forms import ActivityAdminForm

class BaseAdmin(admin.ModelAdmin):
    """Clase base para aplicar el CSS personalizado a todos los modelos de admin"""
    class Media:
        css = {
            "all": ("css/admin.css",)
        }

@admin.register(Activity)
class ActivityAdmin(BaseAdmin):
    """Módulo administrativo para actividades con subida de imagen en Base64"""
    form = ActivityAdminForm
    list_display = ("name", "description")
    exclude = ("photo", "contenido_base64", "tipo_mime")

    def save_model(self, request, obj, form, change):
        """Guarda la imagen subida como texto Base64 en el modelo"""
        if "archivo" in request.FILES:
            archivo_subido = request.FILES["archivo"]
            bytes_archivo = archivo_subido.read()
            obj.contenido_base64 = base64.b64encode(bytes_archivo).decode("utf-8")
            obj.tipo_mime = archivo_subido.content_type
        super().save_model(request, obj, form, change)



#Registro de los modelos para gestionarlos desde el panel
admin.site.register(Profile, BaseAdmin)
admin.site.register(Notification, BaseAdmin)
admin.site.register(Calendar, BaseAdmin)
admin.site.register(Friend, BaseAdmin)
admin.site.register(Message, BaseAdmin)

#Titulos personalizados del admin
admin.site.site_header = "Administración de Fitness Core"
admin.site.site_title = "Fitness Core Admin"
admin.site.index_title = "Panel de Gestión"