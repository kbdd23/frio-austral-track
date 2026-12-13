from django.contrib import admin

from .models import AlertaTermica, LecturaTemperatura


@admin.register(LecturaTemperatura)
class LecturaTemperaturaAdmin(admin.ModelAdmin):
    list_display = ('viaje', 'temperatura', 'fecha_hora', 'estado')
    list_filter = ('estado',)


@admin.register(AlertaTermica)
class AlertaTermicaAdmin(admin.ModelAdmin):
    list_display = ('viaje', 'tipo', 'estado', 'fecha_inicio', 'temperatura_maxima')
    list_filter = ('tipo', 'estado')
