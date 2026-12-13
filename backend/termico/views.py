from django.utils import timezone
from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.permissions import EsAdministradorUOperaciones
from logistica.services import viajes_del_conductor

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
            queryset = queryset.filter(viaje__in=viajes_del_conductor(usuario))
        return queryset

    def perform_update(self, serializer):
        self._impedir_alteracion_del_conductor()
        serializer.save()

    def perform_destroy(self, instance):
        self._impedir_alteracion_del_conductor()
        instance.delete()

    def _impedir_alteracion_del_conductor(self):
        # Las lecturas son evidencia de la cadena de frío: quien conduce no las altera.
        if self.request.user.rol == 'CONDUCTOR':
            raise PermissionDenied('Un conductor no puede modificar ni eliminar lecturas.')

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
        if self.request.user.rol == 'CONDUCTOR':
            queryset = queryset.filter(viaje__in=viajes_del_conductor(self.request.user))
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
        viajes = viajes_del_conductor(request.user) if request.user.rol == 'CONDUCTOR' else None
        return Response({
            **resumen_global(viajes),
            'por_viaje': resumen_por_viaje(viajes),
        })
