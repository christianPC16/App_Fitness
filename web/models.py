"""Modelos de la aplicación Fitness"""
from django.db import models
import uuid
from django.contrib.auth.models import User
from django.core.validators import MinLengthValidator

class Profile(models.Model):
    """Modelo que almacena la información extendida de cada usuario como su foto de perfil"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    photo = models.TextField(blank=True, null=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")

    #Imagen en Base64
    contenido_base64 = models.TextField(default="", blank=True, null=True)
    tipo_mime = models.CharField(max_length=100, blank=True)

    def __str__(self):
        """Devuelve una representación legible del objeto"""
        return f"Perfil de {self.user.username}"

class Notification(models.Model):
    """Modelo que representa las notificaciones dirigidas a un usuario"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    type = models.TextField(validators=[MinLengthValidator(3)])
    date = models.DateField()
    id_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifications")

    def __str__(self):
        """Devuelve una representación legible del objeto"""
        return f"Notificación {self.type} - {self.id_user.username}"

class Activity(models.Model):
    """Modelo que representa una actividad del catálogo"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.TextField()
    description = models.TextField()
    photo = models.TextField(blank=True, null=True)
    performance = models.JSONField(default=dict, blank=True)

    contenido_base64 = models.TextField(default="", blank=True, null=True)
    tipo_mime = models.CharField(max_length=100, blank=True)

    @property
    def es_intensa(self):
        """Propiedad dinámica que indica si la descripcion es larga (>50 carac)"""
        return len(self.description) > 50

    def __str__(self):
        """Devuelve una representación legible del objeto"""
        return self.name

class Calendar(models.Model):
    """Modelo que registra las actividades realizadas por un usuario en una fecha concreta"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    date = models.DateField()
    meta = models.JSONField(default=dict, blank=True)

    id_calender = models.ForeignKey(
        "self", on_delete=models.SET_NULL, null=True, related_name="sub_calendars" 
    )

    id_activity = models.ForeignKey(Activity, on_delete=models.CASCADE, related_name="calendars")
    id_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="calendars")

    def __str__(self):
        """Devuelve una representación legible del objeto"""
        return f"Calendario {self.date} - {self.id_user.username}"

class Friend(models.Model):
    """Modelo que representa una amistad (pendiente o aceptada) entre 2 usuarios"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    id_server = models.ForeignKey(User, on_delete=models.CASCADE, related_name="friends_as_server")
    id_recipe = models.ForeignKey(User, on_delete=models.CASCADE, related_name="friends_as_recipe")

    estado = models.CharField(max_length=20, default="pendiente")
    
    def __str__(self):
        """Devuelve una representación legible del objeto"""
        return f"{self.id_server.username} es amigo de {self.id_recipe.username}"

class Message(models.Model):
    """Modelo que representa un mensaje entre 2 usuarios"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name="messages_sent")
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name="messages_received")
    content = models.TextField()
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """Devuelve una representación legible del objeto"""
        return f"{self.sender.username} -> {self.receiver.username}: {self.content[:30]}"

