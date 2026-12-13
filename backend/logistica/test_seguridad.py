from datetime import timedelta

from django.utils import timezone

from core.testing import CasoConFlota

from .models import Carga, Viaje


class ViajesRechazadosTests(CasoConFlota):
    """Una petición rechazada con 400 no debe dejar cambios en la base."""

    def setUp(self):
        super().setUp()
        self.como(self.operaciones)

    def datos(self, camion, conductor, carga):
        return {
            'camion': camion.pk, 'conductor': conductor.pk, 'ruta': self.viaje.ruta_id,
            'fecha_programada': timezone.now().isoformat(), 'carga_ids': [carga.pk],
        }

    def assert_rechazo_sin_rastro(self, datos, carga):
        respuesta = self.client.post('/api/viajes/', datos, format='json')
        self.assertEqual(respuesta.status_code, 400)
        self.assertEqual(Viaje.objects.count(), 2)
        carga.refresh_from_db()
        self.assertIsNone(carga.viaje)

    def test_camion_en_mantencion(self):
        carga = self.crear_carga()
        camion = self.crear_camion('MT-1', estado='Mantencion')
        self.assert_rechazo_sin_rastro(self.datos(camion, self.crear_conductor('tres'), carga), carga)

    def test_exceso_de_peso(self):
        carga = self.crear_carga(peso=5000)
        camion = self.crear_camion('LB-1')
        self.assert_rechazo_sin_rastro(self.datos(camion, self.crear_conductor('tres'), carga), carga)

    def test_conductor_ocupado(self):
        carga = self.crear_carga()
        camion = self.crear_camion('LB-2')
        self.assert_rechazo_sin_rastro(self.datos(camion, self.viaje.conductor, carga), carga)

    def test_edicion_rechazada_conserva_el_viaje(self):
        pesada = self.crear_carga(peso=5000)
        respuesta = self.client.patch(
            f'/api/viajes/{self.viaje.pk}/', {'carga_ids': [pesada.pk]}, format='json'
        )
        self.assertEqual(respuesta.status_code, 400)
        self.assertEqual(list(Carga.objects.filter(viaje=self.viaje)), [self.carga])

    def test_capacidad_tambien_por_el_endpoint_de_cargas(self):
        pesada = self.crear_carga(peso=950)
        respuesta = self.client.patch(f'/api/cargas/{pesada.pk}/', {'viaje': self.viaje.pk}, format='json')
        self.assertEqual(respuesta.status_code, 400)

    def test_carga_de_viaje_finalizado_es_inmutable(self):
        Viaje.objects.filter(pk=self.viaje.pk).update(estado=Viaje.Estado.FINALIZADO)
        url = f'/api/cargas/{self.carga.pk}/'
        self.assertEqual(self.client.patch(url, {'viaje': None}, format='json').status_code, 400)
        self.assertEqual(self.client.delete(url).status_code, 400)


class RutaDelDiaTests(CasoConFlota):
    def ids(self, recurso):
        return [item['id'] for item in self.client.get(f'/api/{recurso}/').data]

    def test_conductor_solo_ve_lo_de_su_ruta(self):
        self.como(self.conductor)
        self.assertEqual(self.ids('viajes'), [self.viaje.pk])
        self.assertEqual(self.ids('camiones'), [self.viaje.camion_id])
        self.assertEqual(self.ids('rutas'), [self.viaje.ruta_id])
        self.assertEqual(self.ids('cargas'), [self.carga.pk])
        self.assertEqual(self.client.get(f'/api/viajes/{self.viaje_ajeno.pk}/').status_code, 404)

    def test_un_viaje_de_ayer_solo_se_ve_si_sigue_en_curso(self):
        ayer = timezone.now() - timedelta(days=1)
        Viaje.objects.filter(pk=self.viaje.pk).update(fecha_programada=ayer)
        self.como(self.conductor)
        self.assertEqual(self.ids('viajes'), [])
        Viaje.objects.filter(pk=self.viaje.pk).update(estado=Viaje.Estado.EN_CURSO)
        self.assertEqual(self.ids('viajes'), [self.viaje.pk])

    def test_panel_reservado_a_gerencia(self):
        self.como(self.conductor)
        self.assertEqual(self.client.get('/api/dashboard/').status_code, 403)
        self.como(self.operaciones)
        self.assertEqual(self.client.get('/api/dashboard/').status_code, 200)
