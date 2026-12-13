from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CamionViewSet,
    CargaViewSet,
    ConductorViewSet,
    DashboardView,
    RutaViewSet,
    ViajeViewSet,
)

router = DefaultRouter()
router.register('camiones', CamionViewSet, basename='camion')
router.register('conductores', ConductorViewSet, basename='conductor')
router.register('rutas', RutaViewSet, basename='ruta')
router.register('cargas', CargaViewSet, basename='carga')
router.register('viajes', ViajeViewSet, basename='viaje')

urlpatterns = [
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
    path('', include(router.urls)),
]
