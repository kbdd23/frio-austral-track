from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APITestCase

from logistica.models import Camion, Carga, Conductor, Ruta, Viaje

Usuario = get_user_model()


class ReglasNegocioTests(APITestCase):
    def setUp(self):
        self.operaciones = Usuario.objects.create_user(
            username='ops_test', password='Clave12345', rol='OPERACIONES'
        )
        self.conductor_usuario = Usuario.objects.create_user(
            username='conductor_test', password='Clave12345', rol='CONDUCTOR'
        )
        self.otro_usuario = Usuario.objects.create_user(
            username='conductor_dos', password='Clave12345', rol='CONDUCTOR'
        )
        self.client.force_authenticate(self.operaciones)

        self.camion = Camion.objects.create(
            patente='AA-11-22', caracteristicas='Refrigerado', capacidad_carga_kg=1000,
            sede='Puerto Montt', estado=Camion.Estado.DISPONIBLE,
        )
        self.otro_camion = Camion.objects.create(
            patente='BB-33-44', caracteristicas='Refrigerado', capacidad_carga_kg=1000,
            sede='Castro', estado=Camion.Estado.DISPONIBLE,
        )
        self.conductor = Conductor.objects.create(
            usuario=self.conductor_usuario, licencia='LIC-001', sede='Puerto Montt',
        )
        self.otro_conductor = Conductor.objects.create(
            usuario=self.otro_usuario, licencia='LIC-002', sede='Castro',
        )
        self.ruta = Ruta.objects.create(
            origen='Puerto Montt', destino='Castro', distancia_km=200, duracion_min=180,
        )
        self.carga = Carga.objects.create(
            tipo_producto='Salmón', cantidad=10, peso_kg=400,
            cliente_destinatario='Hotel del Sur', condiciones_conservacion='-22 a -18',
        )

    def _datos_viaje(self, **extra):
        datos = {
            'camion': self.camion.id,
            'conductor': self.conductor.id,
            'ruta': self.ruta.id,
            'estado': 'Programado',
            'fecha_programada': timezone.now().isoformat(),
            'carga_ids': [self.carga.id],
        }
        datos.update(extra)
        return datos

    def test_patente_duplicada_es_rechazada(self):
        respuesta = self.client.post('/api/camiones/', {
            'patente': 'AA-11-22', 'caracteristicas': 'Otro',
            'capacidad_carga_kg': 500, 'sede': 'Castro', 'estado': 'Disponible',
        }, format='json')
        self.assertEqual(respuesta.status_code, 400)

    def test_camion_en_mantencion_no_es_asignable(self):
        self.camion.estado = Camion.Estado.MANTENCION
        self.camion.save(update_fields=['estado'])
        respuesta = self.client.post('/api/viajes/', self._datos_viaje(), format='json')
        self.assertEqual(respuesta.status_code, 400)

    def test_peso_sobre_capacidad_es_rechazado(self):
        self.carga.peso_kg = 1200
        self.carga.save(update_fields=['peso_kg'])
        respuesta = self.client.post('/api/viajes/', self._datos_viaje(), format='json')
        self.assertEqual(respuesta.status_code, 400)

    def test_solapamiento_de_conductor_es_rechazado(self):
        self.client.post('/api/viajes/', self._datos_viaje(), format='json')
        segunda = Carga.objects.create(
            tipo_producto='Centolla', cantidad=5, peso_kg=100,
            cliente_destinatario='Supermercados Sur', condiciones_conservacion='-22 a -18',
        )
        respuesta = self.client.post(
            '/api/viajes/',
            self._datos_viaje(conductor=self.otro_conductor.id, carga_ids=[segunda.id]),
            format='json',
        )
        self.assertEqual(respuesta.status_code, 400)

    def test_transicion_invalida_de_estado(self):
        viaje = Viaje.objects.create(
            camion=self.camion, conductor=self.conductor, ruta=self.ruta,
            fecha_programada=timezone.now(),
        )
        respuesta = self.client.patch(
            f'/api/viajes/{viaje.id}/', {'estado': 'Finalizado'}, format='json'
        )
        self.assertEqual(respuesta.status_code, 400)

    def test_viaje_finalizado_no_se_elimina(self):
        viaje = Viaje.objects.create(
            camion=self.camion, conductor=self.conductor, ruta=self.ruta,
            estado=Viaje.Estado.FINALIZADO, fecha_programada=timezone.now(),
        )
        respuesta = self.client.delete(f'/api/viajes/{viaje.id}/')
        self.assertEqual(respuesta.status_code, 400)

    def test_conductor_solo_ve_sus_viajes(self):
        propio = Viaje.objects.create(
            camion=self.camion, conductor=self.conductor, ruta=self.ruta,
            fecha_programada=timezone.now(),
        )
        Viaje.objects.create(
            camion=self.otro_camion, conductor=self.otro_conductor, ruta=self.ruta,
            fecha_programada=timezone.now(),
        )
        self.client.force_authenticate(self.conductor_usuario)
        respuesta = self.client.get('/api/viajes/')
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual([viaje['id'] for viaje in respuesta.data], [propio.id])

    def test_dashboard_calcula_desde_la_base(self):
        respuesta = self.client.get('/api/dashboard/')
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.data['camiones_total'], 2)
        self.assertEqual(respuesta.data['camiones_disponibles'], 2)
