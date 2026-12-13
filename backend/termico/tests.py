from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from core.models import Usuario
from logistica.models import Camion, Conductor, Ruta, Viaje
from termico.models import AlertaTermica, LecturaTemperatura
from termico.services import evaluar_lectura


class EvaluacionTermicaTests(TestCase):
    def setUp(self):
        usuario = Usuario.objects.create_user(
            username='conductor_termico', password='Clave12345', rol='CONDUCTOR'
        )
        self.camion = Camion.objects.create(
            patente='TT-11-22', caracteristicas='Refrigerado', capacidad_carga_kg=1000,
            sede='Castro', estado=Camion.Estado.DISPONIBLE,
        )
        self.conductor = Conductor.objects.create(
            usuario=usuario, licencia='LIC-T', sede='Castro',
        )
        self.ruta = Ruta.objects.create(
            origen='Castro', destino='Puerto Montt', distancia_km=100, duracion_min=90,
        )
        self.viaje = Viaje.objects.create(
            camion=self.camion, conductor=self.conductor, ruta=self.ruta,
            fecha_programada=timezone.now(),
        )
        self.base = timezone.now()

    def _registrar(self, minutos, temperatura, segundos=0):
        lectura = LecturaTemperatura.objects.create(
            viaje=self.viaje, temperatura=temperatura,
            fecha_hora=self.base + timedelta(minutes=minutos, seconds=segundos),
        )
        return evaluar_lectura(lectura)

    def test_lectura_normal(self):
        self.assertEqual(self._registrar(0, -20).estado, 'Normal')

    def test_desviacion_fuera_de_rango(self):
        self.assertEqual(self._registrar(0, -16).estado, 'Desviacion')

    def test_quince_minutos_exactos_no_activan(self):
        self._registrar(0, -14)
        lectura = self._registrar(15, -14)
        self.assertEqual(lectura.estado, 'Desviacion')
        self.assertEqual(AlertaTermica.objects.count(), 0)

    def test_quince_minutos_y_un_segundo_activan(self):
        self._registrar(0, -14)
        lectura = self._registrar(15, -14, segundos=1)
        self.assertEqual(lectura.estado, 'Alerta')
        self.assertEqual(AlertaTermica.objects.filter(tipo='Alerta').count(), 1)

    def test_ruptura_sobre_menos_doce(self):
        self._registrar(0, -11)
        lectura = self._registrar(15, -11, segundos=1)
        self.assertEqual(lectura.estado, 'Ruptura')
        self.assertTrue(AlertaTermica.objects.filter(tipo='Ruptura').exists())

    def test_sin_alertas_duplicadas(self):
        self._registrar(0, -14)
        self._registrar(15, -14, segundos=1)
        self._registrar(20, -14)
        self.assertEqual(
            AlertaTermica.objects.filter(tipo='Alerta', estado='Activa').count(), 1
        )

    def test_alerta_se_cierra_al_normalizar(self):
        self._registrar(0, -14)
        self._registrar(15, -14, segundos=1)
        self._registrar(20, -20)
        self.assertEqual(AlertaTermica.objects.filter(estado='Activa').count(), 0)
        self.assertEqual(AlertaTermica.objects.filter(estado='Resuelta').count(), 1)

    def test_nueva_anomalia_genera_nueva_alerta(self):
        self._registrar(0, -14)
        self._registrar(15, -14, segundos=1)
        self._registrar(20, -20)
        self._registrar(25, -14)
        self._registrar(40, -14, segundos=1)
        self.assertEqual(AlertaTermica.objects.filter(tipo='Alerta').count(), 2)
