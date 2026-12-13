"""Reglas de acceso compartidas por logística y monitoreo térmico."""
from datetime import datetime, time, timedelta

from django.db.models import Q
from django.utils import timezone

from .models import Viaje


def viajes_del_conductor(usuario):
    """Ruta del día del conductor (OWASP A01): viajes de hoy y el que está en curso.

    Se compara por rango horario para no depender de las tablas de zonas
    horarias de MySQL, que el filtro `__date` requiere.
    """
    inicio = timezone.make_aware(datetime.combine(timezone.localdate(), time.min))
    return Viaje.objects.filter(conductor__usuario=usuario).filter(
        Q(estado=Viaje.Estado.EN_CURSO)
        | Q(fecha_programada__gte=inicio, fecha_programada__lt=inicio + timedelta(days=1))
    )
