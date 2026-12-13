from django.contrib.auth.models import AbstractUser
from django.db import models


class Usuario(AbstractUser):
    class Rol(models.TextChoices):
        ADMINISTRADOR = 'ADMINISTRADOR', 'Administrador'
        OPERACIONES = 'OPERACIONES', 'Encargado de operaciones'
        CONDUCTOR = 'CONDUCTOR', 'Conductor'

    rol = models.CharField(max_length=20, choices=Rol.choices, default=Rol.CONDUCTOR)
    telefono = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        return f'{self.username} ({self.get_rol_display()})'
