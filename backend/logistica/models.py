from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Sum

from core.models import Usuario


class Camion(models.Model):
    class Estado(models.TextChoices):
        DISPONIBLE = 'Disponible', 'Disponible'
        EN_RUTA = 'En Ruta', 'En Ruta'
        MANTENCION = 'Mantencion', 'Mantencion'
        FUERA_SERVICIO = 'Fuera de Servicio', 'Fuera de Servicio'

    class Sede(models.TextChoices):
        PUERTO_MONTT = 'Puerto Montt', 'Puerto Montt'
        CASTRO = 'Castro', 'Castro'
        PUNTA_ARENAS = 'Punta Arenas', 'Punta Arenas'

    patente = models.CharField(max_length=12, unique=True)
    caracteristicas = models.CharField(max_length=255)
    capacidad_carga_kg = models.DecimalField(max_digits=10, decimal_places=2)
    sede = models.CharField(max_length=30, choices=Sede.choices, default=Sede.PUERTO_MONTT)
    estado = models.CharField(max_length=20, choices=Estado.choices, default=Estado.DISPONIBLE)

    def __str__(self):
        return f'{self.patente} ({self.estado})'


class Conductor(models.Model):
    usuario = models.OneToOneField(Usuario, on_delete=models.PROTECT, related_name='conductor')
    licencia = models.CharField(max_length=30, unique=True)
    sede = models.CharField(max_length=30, choices=Camion.Sede.choices)
    disponibilidad = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.usuario.get_full_name() or self.usuario.username} — {self.licencia}'


class Ruta(models.Model):
    origen = models.CharField(max_length=120)
    destino = models.CharField(max_length=120)
    distancia_km = models.DecimalField(max_digits=8, decimal_places=2)
    duracion_min = models.PositiveIntegerField()

    def __str__(self):
        return f'{self.origen} → {self.destino}'


class Carga(models.Model):
    tipo_producto = models.CharField(max_length=120)
    cantidad = models.PositiveIntegerField()
    peso_kg = models.DecimalField(max_digits=10, decimal_places=2)
    cliente_destinatario = models.CharField(max_length=120)
    condiciones_conservacion = models.CharField(max_length=255)
    viaje = models.ForeignKey(
        'Viaje', on_delete=models.SET_NULL, null=True, blank=True, related_name='cargas'
    )

    def __str__(self):
        return f'{self.tipo_producto} x{self.cantidad} ({self.peso_kg} kg)'


class Viaje(models.Model):
    class Estado(models.TextChoices):
        PROGRAMADO = 'Programado', 'Programado'
        EN_CURSO = 'En Curso', 'En Curso'
        FINALIZADO = 'Finalizado', 'Finalizado'
        CANCELADO = 'Cancelado', 'Cancelado'

    camion = models.ForeignKey(Camion, on_delete=models.PROTECT, related_name='viajes')
    conductor = models.ForeignKey(Conductor, on_delete=models.PROTECT, related_name='viajes')
    ruta = models.ForeignKey(Ruta, on_delete=models.PROTECT, related_name='viajes')
    estado = models.CharField(max_length=20, choices=Estado.choices, default=Estado.PROGRAMADO)
    fecha_programada = models.DateTimeField()
    fecha_inicio = models.DateTimeField(null=True, blank=True)
    fecha_fin = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f'Viaje {self.id} — {self.camion.patente} ({self.estado})'

    def peso_total_cargas(self):
        return self.cargas.aggregate(total=Sum('peso_kg'))['total'] or 0

    def clean(self):
        # RN-A02: vehículo fuera de servicio o en mantención no es asignable.
        if self.camion.estado in (Camion.Estado.MANTENCION, Camion.Estado.FUERA_SERVICIO):
            raise ValidationError('El camión está fuera de servicio o en mantención y no puede asignarse.')

        # RN-A05: un viaje debe tener camión, conductor y ruta antes de iniciar.
        if self.estado in (Viaje.Estado.EN_CURSO, Viaje.Estado.FINALIZADO):
            if not (self.camion_id and self.conductor_id and self.ruta_id):
                raise ValidationError('El viaje requiere camión, conductor y ruta antes de iniciar.')
            if self.cargas.count() == 0:
                raise ValidationError('El viaje requiere al menos una carga asignada antes de iniciar.')

        # RN-A04: peso total de cargas no puede superar la capacidad del camión.
        peso = self.peso_total_cargas()
        if self.camion_id and peso > self.camion.capacidad_carga_kg:
            raise ValidationError(
                f'El peso total ({peso} kg) supera la capacidad del camión '
                f'({self.camion.capacidad_carga_kg} kg).'
            )

        # RN-A03: un conductor o camión no puede estar en dos viajes activos a la vez.
        if self.conductor_id:
            activos = Viaje.objects.filter(conductor=self.conductor).exclude(
                estado__in=(Viaje.Estado.FINALIZADO, Viaje.Estado.CANCELADO)
            ).exclude(pk=self.pk)
            if activos.exists():
                raise ValidationError('El conductor ya tiene un viaje programado o en curso.')
        if self.camion_id:
            activos = Viaje.objects.filter(camion=self.camion).exclude(
                estado__in=(Viaje.Estado.FINALIZADO, Viaje.Estado.CANCELADO)
            ).exclude(pk=self.pk)
            if activos.exists():
                raise ValidationError('El camión ya tiene un viaje programado o en curso.')

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
