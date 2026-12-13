from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AlertaTermicaViewSet, LecturaViewSet, ResumenTermicoView

router = DefaultRouter()
router.register('lecturas', LecturaViewSet, basename='lectura')
router.register('alertas', AlertaTermicaViewSet, basename='alerta')

urlpatterns = [
    path('termico/resumen/', ResumenTermicoView.as_view(), name='termico_resumen'),
    path('', include(router.urls)),
]
