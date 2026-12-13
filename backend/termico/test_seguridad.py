from datetime import timedelta

from django.utils import timezone

from core.testing import CasoConFlota

from .models import AlertaTermica, LecturaTemperatura
from .services import evaluar_lectura


class CasoTermico(CasoConFlota):
    def setUp(self):
        super().setUp()
        self.t0 = timezone.now() - timedelta(hours=3)

    def leer(self, temperatura, viaje=None, **delta):
        lectura = LecturaTemperatura.objects.create(
            viaje=viaje or self.viaje, temperatura=temperatura, fecha_hora=self.t0 + timedelta(**delta)
        )
        lectura.refresh_from_db()
        return evaluar_lectura(lectura)

    def tipos(self):
        return sorted(AlertaTermica.objects.values_list('tipo', flat=True))


class BordesDeQuinceMinutosTests(CasoTermico):
    def comprobar(self, temperatura, segundos, estado, tipos):
        LecturaTemperatura.objects.all().delete()
        AlertaTermica.objects.all().delete()
        self.leer(temperatura, seconds=0)
        self.assertEqual(self.leer(temperatura, seconds=segundos).estado, estado)
        self.assertEqual(self.tipos(), tipos)

    def test_sobre_menos_15(self):
        self.comprobar(-14, 899, 'Desviacion', [])
        self.comprobar(-14, 900, 'Desviacion', [])
        self.comprobar(-14, 901, 'Alerta', ['Alerta'])

    def test_sobre_menos_12(self):
        self.comprobar(-11, 899, 'Desviacion', [])
        self.comprobar(-11, 900, 'Desviacion', [])
        self.comprobar(-11, 901, 'Ruptura', ['Alerta', 'Ruptura'])

    def test_valor_igual_al_umbral_no_cuenta(self):
        self.comprobar(-15, 901, 'Desviacion', [])
        self.comprobar(-12, 901, 'Alerta', ['Alerta'])


class AccesoConductorTests(CasoTermico):
    def test_no_modifica_ni_elimina_sus_lecturas(self):
        lectura = self.leer(-14, minutes=0)
        self.como(self.conductor)
        url = f'/api/lecturas/{lectura.pk}/'
        self.assertEqual(self.client.patch(url, {'temperatura': '-20.00'}).status_code, 403)
        self.assertEqual(self.client.delete(url).status_code, 403)
        lectura.refresh_from_db()
        self.assertEqual(lectura.temperatura, -14)

    def test_solo_ve_alertas_y_resumen_de_su_ruta(self):
        for viaje in (self.viaje, self.viaje_ajeno):
            self.leer(-14, viaje=viaje, minutes=0)
            self.leer(-14, viaje=viaje, minutes=16)
        self.como(self.conductor)
        self.assertEqual([a['viaje'] for a in self.client.get('/api/alertas/').data], [self.viaje.pk])
        resumen = self.client.get('/api/termico/resumen/').data
        self.assertEqual(resumen['lecturas_total'], 2)
        self.assertEqual([v['viaje_id'] for v in resumen['por_viaje']], [self.viaje.pk])

    def test_no_registra_lecturas_en_viajes_ajenos(self):
        self.como(self.conductor)
        respuesta = self.client.post('/api/lecturas/', {
            'viaje': self.viaje_ajeno.pk, 'temperatura': '-20.00', 'fecha_hora': self.t0.isoformat(),
        })
        self.assertEqual(respuesta.status_code, 403)
