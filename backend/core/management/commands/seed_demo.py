from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models import Usuario
from logistica.models import Camion, Carga, Conductor, Ruta, Viaje
from termico.models import LecturaTemperatura
from termico.services import evaluar_lectura


class Command(BaseCommand):
    help = 'Crea usuarios de prueba y datos demo del Anexo A (logística), de forma idempotente.'

    def handle(self, *args, **options):
        admin, _ = Usuario.objects.get_or_create(
            username='admin', defaults={
                'email': 'admin@frio-austral.cl', 'rol': 'ADMINISTRADOR',
                'is_superuser': True, 'is_staff': True,
            }
        )
        admin.set_password('Admin12345')
        admin.save()

        operaciones, _ = Usuario.objects.get_or_create(
            username='operaciones', defaults={
                'email': 'operaciones@frio-austral.cl', 'rol': 'OPERACIONES',
                'first_name': 'Carla', 'last_name': 'Ríos',
            }
        )
        operaciones.set_password('Ops12345')
        operaciones.save()

        conductor_usuario, _ = Usuario.objects.get_or_create(
            username='conductor', defaults={
                'email': 'conductor@frio-austral.cl', 'rol': 'CONDUCTOR',
                'first_name': 'Juan', 'last_name': 'Pérez',
            }
        )
        conductor_usuario.set_password('Conductor123')
        conductor_usuario.save()

        camion1, _ = Camion.objects.get_or_create(
            patente='BB-22-33', defaults={
                'caracteristicas': 'Camión refrigerado 12 m³',
                'capacidad_carga_kg': 8000, 'sede': Camion.Sede.PUERTO_MONTT,
                'estado': Camion.Estado.DISPONIBLE,
            }
        )
        camion2, _ = Camion.objects.get_or_create(
            patente='CD-44-55', defaults={
                'caracteristicas': 'Camión refrigerado 8 m³',
                'capacidad_carga_kg': 5000, 'sede': Camion.Sede.CASTRO,
                'estado': Camion.Estado.MANTENCION,
            }
        )
        camion3, _ = Camion.objects.get_or_create(
            patente='EF-66-77', defaults={
                'caracteristicas': 'Camión refrigerado 10 m³',
                'capacidad_carga_kg': 6500, 'sede': Camion.Sede.PUNTA_ARENAS,
                'estado': Camion.Estado.DISPONIBLE,
            }
        )

        # Flota completa de 35 camiones distribuida en las tres sedes
        sedes = [Camion.Sede.PUERTO_MONTT, Camion.Sede.CASTRO, Camion.Sede.PUNTA_ARENAS]
        estados = [
            Camion.Estado.DISPONIBLE, Camion.Estado.DISPONIBLE, Camion.Estado.EN_RUTA,
            Camion.Estado.DISPONIBLE, Camion.Estado.MANTENCION, Camion.Estado.DISPONIBLE,
            Camion.Estado.FUERA_SERVICIO,
        ]
        numero = 0
        while Camion.objects.count() < 35:
            numero += 1
            sede = sedes[(numero - 1) % len(sedes)]
            Camion.objects.get_or_create(
                patente=f'FL-{numero:02d}',
                defaults={
                    'caracteristicas': f'Camión refrigerado {10 + (numero % 6)} m³',
                    'capacidad_carga_kg': 5000 + (numero % 5) * 500,
                    'sede': sede,
                    'estado': estados[(numero - 1) % len(estados)],
                },
            )

        conductor, _ = Conductor.objects.get_or_create(
            usuario=conductor_usuario, defaults={
                'licencia': 'LIC-12345', 'sede': Camion.Sede.PUERTO_MONTT,
                'disponibilidad': True,
            }
        )

        ruta1, _ = Ruta.objects.get_or_create(
            origen='Puerto Montt', destino='Hotel del Sur', defaults={
                'distancia_km': 120, 'duracion_min': 150,
            }
        )
        ruta2, _ = Ruta.objects.get_or_create(
            origen='Castro', destino='Santiago', defaults={
                'distancia_km': 1050, 'duracion_min': 840,
            }
        )

        carga1, _ = Carga.objects.get_or_create(
            tipo_producto='Salmón premium', defaults={
                'cantidad': 200, 'peso_kg': 4000,
                'cliente_destinatario': 'Hotel del Sur',
                'condiciones_conservacion': '-22 a -18 °C',
            }
        )
        carga2, _ = Carga.objects.get_or_create(
            tipo_producto='Centolla', defaults={
                'cantidad': 50, 'peso_kg': 500,
                'cliente_destinatario': 'Supermercados Sur',
                'condiciones_conservacion': '-22 a -18 °C',
            }
        )

        viaje, _ = Viaje.objects.get_or_create(
            camion=camion1, conductor=conductor, ruta=ruta1, defaults={
                'estado': Viaje.Estado.PROGRAMADO,
                'fecha_programada': timezone.now(),
            }
        )
        carga1.viaje = viaje
        carga2.viaje = viaje
        carga1.save(update_fields=['viaje'])
        carga2.save(update_fields=['viaje'])

        if not viaje.lecturas.exists():
            base = timezone.now() - timedelta(hours=2)
            serie = [
                (0, -19), (5, -19.5), (10, -19),
                (15, -14), (20, -14.5), (25, -14), (30, -14.5), (35, -14),
                (40, -11), (45, -11.5), (50, -11), (55, -11), (60, -11),
            ]
            for minuto, temperatura in serie:
                lectura = LecturaTemperatura.objects.create(
                    viaje=viaje,
                    temperatura=temperatura,
                    fecha_hora=base + timedelta(minutes=minuto),
                )
                evaluar_lectura(lectura)

        self.stdout.write(self.style.SUCCESS(
            'Usuarios y datos demo listos. '
            'admin/Admin12345, operaciones/Ops12345, conductor/Conductor123'
        ))
