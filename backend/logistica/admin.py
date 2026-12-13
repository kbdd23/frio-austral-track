from django.contrib import admin

from .models import Camion, Carga, Conductor, Ruta, Viaje


@admin.register(Camion)
class CamionAdmin(admin.ModelAdmin):
    list_display = ('patente', 'sede', 'estado', 'capacidad_carga_kg')
    list_filter = ('sede', 'estado')


@admin.register(Conductor)
class ConductorAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'licencia', 'sede', 'disponibilidad')
    list_filter = ('sede', 'disponibilidad')


@admin.register(Ruta)
class RutaAdmin(admin.ModelAdmin):
    list_display = ('origen', 'destino', 'distancia_km', 'duracion_min')


@admin.register(Carga)
class CargaAdmin(admin.ModelAdmin):
    list_display = ('tipo_producto', 'cantidad', 'peso_kg', 'cliente_destinatario', 'viaje')


@admin.register(Viaje)
class ViajeAdmin(admin.ModelAdmin):
    list_display = ('id', 'camion', 'conductor', 'ruta', 'estado', 'fecha_programada')
    list_filter = ('estado',)
