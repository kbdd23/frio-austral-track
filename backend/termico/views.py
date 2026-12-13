from django.utils import timezone
from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.permissions import EsAdministradorUOperaciones

from .models import AlertaTermica, LecturaTemperatura
from .serializers import AlertaTermicaSerializer, LecturaTemperaturaSerializer
from .services import resumen_global, resumen_por_viaje


class LecturaViewSet(viewsets.ModelViewSet):
    serializer_class = LecturaTemperaturaSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        usuario = self.request.user
        queryset = LecturaTemperatura.objects.select_related('viaje', 'viaje__camion')
        if usuario.rol == 'CONDUCTOR':
            queryset = queryset.filter(viaje__conductor__usuario=usuario)
        return queryset

    def perform_create(self, serializer):
        viaje = serializer.validated_data['viaje']
        if self.request.user.rol == 'CONDUCTOR' and viaje.conductor.usuario_id != self.request.user.id:
            raise PermissionDenied('Solo puede registrar lecturas de sus propios viajes.')
        serializer.save()


class AlertaTermicaViewSet(viewsets.ModelViewSet):
    serializer_class = AlertaTermicaSerializer
    permission_classes = [EsAdministradorUOperaciones]
    http_method_names = ['get', 'patch', 'head', 'options']

    def get_queryset(self):
        queryset = AlertaTermica.objects.select_related('viaje', 'viaje__camion')
        estado = self.request.query_params.get('estado')
        if estado:
            queryset = queryset.filter(estado=estado)
        return queryset

    def perform_update(self, serializer):
        estado = serializer.validated_data.get('estado')
        if estado == AlertaTermica.Estado.RESUELTA:
            serializer.save(fecha_resolucion=timezone.now())
        else:
            serializer.save()


class ResumenTermicoView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            **resumen_global(),
            'por_viaje': resumen_por_viaje(),
        })
