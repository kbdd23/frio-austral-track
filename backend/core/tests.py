from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

Usuario = get_user_model()


class AutenticacionTests(APITestCase):
    def setUp(self):
        self.admin = Usuario.objects.create_user(
            username='admin_test', password='Clave12345', rol='ADMINISTRADOR'
        )
        self.conductor = Usuario.objects.create_user(
            username='conductor_test', password='Clave12345', rol='CONDUCTOR'
        )

    def test_login_devuelve_tokens_y_rol(self):
        respuesta = self.client.post(
            '/api/auth/login/',
            {'username': 'admin_test', 'password': 'Clave12345'},
            format='json',
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn('access', respuesta.data)
        self.assertIn('refresh', respuesta.data)
        self.assertEqual(respuesta.data['usuario']['rol'], 'ADMINISTRADOR')

    def test_endpoint_sin_token_devuelve_401(self):
        respuesta = self.client.get('/api/camiones/')
        self.assertEqual(respuesta.status_code, 401)

    def test_conductor_no_puede_crear_camion(self):
        self.client.force_authenticate(self.conductor)
        respuesta = self.client.post(
            '/api/camiones/',
            {
                'patente': 'ZZ-99-99',
                'caracteristicas': 'No autorizado',
                'capacidad_carga_kg': 1000,
                'sede': 'Castro',
                'estado': 'Disponible',
            },
            format='json',
        )
        self.assertEqual(respuesta.status_code, 403)
