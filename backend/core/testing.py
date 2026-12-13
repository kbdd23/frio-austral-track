"""Datos comunes para las pruebas de la API."""
from django.utils import timezone
from rest_framework.test import APITestCase

from core.models import Usuario
from logistica.models import Camion, Carga, Conductor, Ruta, Viaje


class CasoConFlota(APITestCase):
    """Dos conductores, cada uno con su camión, ruta, carga y viaje de hoy."""

    def setUp(self):
        self.operaciones = Usuario.objects.create_user('operaciones', password='clave-prueba', rol='OPERACIONES')
        self.viaje, self.carga = self.crear_viaje('uno')
        self.viaje_ajeno, self.carga_ajena = self.crear_viaje('dos')
        self.conductor = self.viaje.conductor.usuario

    def crear_camion(self, patente, **campos):
        return Camion.objects.create(
            patente=patente, caracteristicas='Refrigerado', capacidad_carga_kg=1000, **campos
        )

    def crear_conductor(self, nombre):
        usuario = Usuario.objects.create_user(nombre, password='clave-prueba', rol='CONDUCTOR')
        return Conductor.objects.create(usuario=usuario, licencia=f'LIC-{nombre}', sede='Castro')

    def crear_carga(self, peso=100, viaje=None):
        return Carga.objects.create(
            tipo_producto='Centolla', cantidad=1, peso_kg=peso, viaje=viaje,
            cliente_destinatario='Hotel del Sur', condiciones_conservacion='-22 a -18 °C',
        )

    def crear_viaje(self, nombre, **campos):
        viaje = Viaje.objects.create(
            camion=self.crear_camion(f'PT-{nombre}'), conductor=self.crear_conductor(nombre),
            ruta=Ruta.objects.create(origen='Castro', destino=nombre, distancia_km=1, duracion_min=1),
            **{'fecha_programada': timezone.now(), **campos},
        )
        return viaje, self.crear_carga(viaje=viaje)

    def como(self, usuario):
        self.client.force_authenticate(usuario)
