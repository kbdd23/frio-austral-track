from django.db.models import Count
from rest_framework import viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from core.permissions import EsAdministradorUOperaciones, EsGerencia

from .models import Camion, Carga, Conductor, Ruta, Viaje
from .serializers import (
    CamionSerializer,
    CargaSerializer,
    ConductorSerializer,
    RutaSerializer,
    ViajeSerializer,
)
from .services import viajes_del_conductor


class CamionViewSet(viewsets.ModelViewSet):
    serializer_class = CamionSerializer
    permission_classes = [EsAdministradorUOperaciones]

    def get_queryset(self):
        usuario = self.request.user
        queryset = Camion.objects.all().order_by('patente')
        if usuario.rol == 'CONDUCTOR':
            return queryset.filter(viajes__in=viajes_del_conductor(usuario)).distinct()
        return queryset


class ConductorViewSet(viewsets.ModelViewSet):
    serializer_class = ConductorSerializer
    permission_classes = [EsAdministradorUOperaciones]

    def get_queryset(self):
        usuario = self.request.user
        queryset = Conductor.objects.select_related('usuario').order_by('id')
        if usuario.rol == 'CONDUCTOR':
            return queryset.filter(usuario=usuario)
        return queryset


class RutaViewSet(viewsets.ModelViewSet):
    serializer_class = RutaSerializer
    permission_classes = [EsAdministradorUOperaciones]

    def get_queryset(self):
        usuario = self.request.user
        queryset = Ruta.objects.all().order_by('id')
        if usuario.rol == 'CONDUCTOR':
            return queryset.filter(viajes__in=viajes_del_conductor(usuario)).distinct()
        return queryset


class CargaViewSet(viewsets.ModelViewSet):
    serializer_class = CargaSerializer
    permission_classes = [EsAdministradorUOperaciones]

    def get_queryset(self):
        usuario = self.request.user
        queryset = Carga.objects.all().order_by('id')
        if usuario.rol == 'CONDUCTOR':
            return queryset.filter(viaje__in=viajes_del_conductor(usuario))
        return queryset

    def perform_destroy(self, instance):
        if instance.viaje and instance.viaje.estado == Viaje.Estado.FINALIZADO:
            raise ValidationError({'detalle': 'La carga pertenece a un viaje finalizado (RN-A07).'})
        instance.delete()


class ViajeViewSet(viewsets.ModelViewSet):
    serializer_class = ViajeSerializer
    permission_classes = [EsAdministradorUOperaciones]

    def get_queryset(self):
        usuario = self.request.user
        queryset = Viaje.objects.select_related('camion', 'conductor', 'ruta').order_by('id')
        if usuario.rol == 'CONDUCTOR':
            return queryset.filter(pk__in=viajes_del_conductor(usuario))
        return queryset

    def destroy(self, request, *args, **kwargs):
        viaje = self.get_object()
        if viaje.estado in (Viaje.Estado.FINALIZADO, Viaje.Estado.EN_CURSO):
            return Response(
                {'detalle': 'Un viaje finalizado o en curso no puede eliminarse (RN-A07/RN-A09).'},
                status=400,
            )
        viaje.cargas.update(viaje=None)
        return super().destroy(request, *args, **kwargs)


class DashboardView(APIView):
    permission_classes = [EsGerencia]

    def get(self, request):
        camiones_por_sede = list(
            Camion.objects.values('sede').annotate(total=Count('id')).order_by('sede')
        )
        from termico.services import resumen_global

        return Response({
            'camiones_total': Camion.objects.count(),
            'camiones_disponibles': Camion.objects.filter(estado=Camion.Estado.DISPONIBLE).count(),
            'camiones_en_ruta': Camion.objects.filter(estado=Camion.Estado.EN_RUTA).count(),
            'viajes_programados': Viaje.objects.filter(estado=Viaje.Estado.PROGRAMADO).count(),
            'viajes_en_curso': Viaje.objects.filter(estado=Viaje.Estado.EN_CURSO).count(),
            'viajes_finalizados': Viaje.objects.filter(estado=Viaje.Estado.FINALIZADO).count(),
            'camiones_por_sede': camiones_por_sede,
            **resumen_global(),
        })
