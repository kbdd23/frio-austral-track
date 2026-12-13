from django.db import models

from logistica.models import Viaje


class LecturaTemperatura(models.Model):
    class Estado(models.TextChoices):
        NORMAL = 'Normal', 'Normal'
        DESVIACION = 'Desviacion', 'Desviación térmica'
        ALERTA = 'Alerta', 'Alerta crítica'
        RUPTURA = 'Ruptura', 'Ruptura de cadena'

    viaje = models.ForeignKey(Viaje, on_delete=models.CASCADE, related_name='lecturas')
    temperatura = models.DecimalField(max_digits=5, decimal_places=2)
    fecha_hora = models.DateTimeField()
    estado = models.CharField(max_length=20, choices=Estado.choices, default=Estado.NORMAL)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha_hora']
        unique_together = ('viaje', 'fecha_hora')

    def __str__(self):
        return f'{self.viaje_id} — {self.temperatura} °C ({self.estado})'


class AlertaTermica(models.Model):
    class Tipo(models.TextChoices):
        ALERTA = 'Alerta', 'Alerta por -15 °C'
        RUPTURA = 'Ruptura', 'Ruptura por -12 °C'

    class Estado(models.TextChoices):
        ACTIVA = 'Activa', 'Activa'
        RESUELTA = 'Resuelta', 'Resuelta'

    viaje = models.ForeignKey(Viaje, on_delete=models.CASCADE, related_name='alertas')
    tipo = models.CharField(max_length=20, choices=Tipo.choices)
    estado = models.CharField(max_length=20, choices=Estado.choices, default=Estado.ACTIVA)
    fecha_inicio = models.DateTimeField()
    fecha_resolucion = models.DateTimeField(null=True, blank=True)
    temperatura_maxima = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    descripcion = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ['-fecha_inicio']

    def __str__(self):
        return f'{self.tipo} — viaje {self.viaje_id} ({self.estado})'
