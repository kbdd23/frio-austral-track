from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models import Usuario
from logistica.models import Camion, Carga, Conductor, Ruta, Viaje
from termico.models import LecturaTemperatura
from termico.services import evaluar_lectura


class Command(BaseCommand):
    help = 'Crea usuarios de prueba y datos demo del Anexo A (logística), de forma idempotente.'

    @staticmethod
    def obtener_o_crear(modelo, filtros, valores):
        """Devuelve el primer registro que cumpla los filtros o lo crea."""
        objeto = modelo.objects.filter(**filtros).first()
        if objeto:
            return objeto
        return modelo.objects.create(**filtros, **valores)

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

        ruta1 = self.obtener_o_crear(
            Ruta, {'origen': 'Puerto Montt', 'destino': 'Hotel del Sur'},
            {'distancia_km': 120, 'duracion_min': 150},
        )
        ruta2 = self.obtener_o_crear(
            Ruta, {'origen': 'Castro', 'destino': 'Santiago'},
            {'distancia_km': 1050, 'duracion_min': 840},
        )

        carga1 = self.obtener_o_crear(
            Carga, {'tipo_producto': 'Salmón premium'},
            {
                'cantidad': 200, 'peso_kg': 4000,
                'cliente_destinatario': 'Hotel del Sur',
                'condiciones_conservacion': '-22 a -18 °C',
            },
        )
        carga2 = self.obtener_o_crear(
            Carga, {'tipo_producto': 'Centolla'},
            {
                'cantidad': 50, 'peso_kg': 500,
                'cliente_destinatario': 'Supermercados Sur',
                'condiciones_conservacion': '-22 a -18 °C',
            },
        )

        viaje = self.obtener_o_crear(
            Viaje, {'camion': camion1, 'conductor': conductor, 'ruta': ruta1},
            {'estado': Viaje.Estado.PROGRAMADO, 'fecha_programada': timezone.now()},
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

        # Viajes adicionales con cargas para la demostración
        conductores_extra = [
            ('conductor2', 'María', 'Soto', 'LIC-200', Camion.Sede.CASTRO),
            ('conductor3', 'Pedro', 'Muñoz', 'LIC-300', Camion.Sede.PUERTO_MONTT),
            ('conductor4', 'Camila', 'Rojas', 'LIC-400', Camion.Sede.PUNTA_ARENAS),
            ('conductor5', 'Luis', 'Fuentes', 'LIC-500', Camion.Sede.CASTRO),
        ]
        cargas_extra = [
            ('Mejillones premium', 150, 2500, 'Supermercados Sur'),
            ('Reineta fresca', 100, 1500, 'Hotel del Sur'),
            ('Congrio dorado', 80, 1200, 'Supermercados Sur'),
            ('Machas', 40, 600, 'Hotel del Sur'),
        ]
        viajes_extra = [
            ('FL-01', 'conductor2', ruta2, Viaje.Estado.PROGRAMADO, 'Mejillones premium'),
            ('FL-03', 'conductor3', ruta1, Viaje.Estado.EN_CURSO, 'Reineta fresca'),
            ('FL-04', 'conductor4', ruta2, Viaje.Estado.FINALIZADO, 'Congrio dorado'),
            ('FL-08', 'conductor5', ruta1, Viaje.Estado.PROGRAMADO, 'Machas'),
        ]

        for username, nombre, apellido, licencia, sede in conductores_extra:
            usuario_extra, _ = Usuario.objects.get_or_create(
                username=username, defaults={
                    'email': f'{username}@frio-austral.cl', 'rol': 'CONDUCTOR',
                    'first_name': nombre, 'last_name': apellido,
                }
            )
            usuario_extra.set_password('Conductor123')
            usuario_extra.save()
            Conductor.objects.get_or_create(
                usuario=usuario_extra,
                defaults={'licencia': licencia, 'sede': sede, 'disponibilidad': True},
            )

        for tipo, cantidad, peso, cliente in cargas_extra:
            self.obtener_o_crear(
                Carga, {'tipo_producto': tipo},
                {
                    'cantidad': cantidad, 'peso_kg': peso,
                    'cliente_destinatario': cliente,
                    'condiciones_conservacion': '-22 a -18 °C',
                },
            )

        # Cargas libres para poder asignar a viajes nuevos
        cargas_libres = [
            ('Pescado fresco', 120, 1800, 'Hotel del Sur'),
            ('Centolla del sur', 30, 400, 'Supermercados Sur'),
        ]
        for tipo, cantidad, peso, cliente in cargas_libres:
            self.obtener_o_crear(
                Carga, {'tipo_producto': tipo},
                {
                    'cantidad': cantidad, 'peso_kg': peso,
                    'cliente_destinatario': cliente,
                    'condiciones_conservacion': '-22 a -18 °C',
                },
            )

        for patente, username, ruta, estado, tipo in viajes_extra:
            camion_extra = Camion.objects.filter(patente=patente).first()
            conductor_extra = Conductor.objects.filter(usuario__username=username).first()
            carga_extra = Carga.objects.filter(tipo_producto=tipo).first()
            if not (camion_extra and conductor_extra and carga_extra):
                continue
            viaje_extra = self.obtener_o_crear(
                Viaje,
                {'camion': camion_extra, 'conductor': conductor_extra, 'ruta': ruta},
                {'estado': estado, 'fecha_programada': timezone.now()},
            )
            if viaje_extra.cargas.count() == 0:
                carga_extra.viaje = viaje_extra
                carga_extra.save(update_fields=['viaje'])

        self.stdout.write(self.style.SUCCESS(
            'Usuarios y datos demo listos. '
            'admin/Admin12345, operaciones/Ops12345, conductor/Conductor123'
        ))
