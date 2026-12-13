"""Lógica de evaluación térmica.

Reutiliza las reglas del MVP de la Evaluación 3 (modulo_b_termico.py):
rango normal entre -22 °C y -18 °C, alerta crítica sobre -15 °C y ruptura de
cadena sobre -12 °C, ambas con persistencia superior a 15 minutos.
"""
from datetime import timedelta
from decimal import Decimal

from django.db.models import Avg, Count

from .models import AlertaTermica, LecturaTemperatura

RANGO_MIN = Decimal('-22.00')
RANGO_MAX = Decimal('-18.00')
UMBRAL_ALERTA = Decimal('-15.00')
UMBRAL_RUPTURA = Decimal('-12.00')
MINUTOS_PERSISTENCIA = 15


def inicio_anomalia(viaje, umbral, fecha_hora):
    """Primera lectura consecutiva por encima del umbral, hacia atrás en el tiempo."""
    lecturas = (
        LecturaTemperatura.objects
        .filter(viaje=viaje, fecha_hora__lte=fecha_hora)
        .order_by('-fecha_hora')
    )
    inicio = None
    for lectura in lecturas:
        if lectura.temperatura > umbral:
            inicio = lectura.fecha_hora
        else:
            break
    return inicio


def asegurar_alerta(lectura, tipo, inicio):
    """Evita alertas duplicadas para una misma anomalía activa (RN-B07)."""
    activa = AlertaTermica.objects.filter(
        viaje=lectura.viaje, tipo=tipo, estado=AlertaTermica.Estado.ACTIVA
    ).first()
    if activa:
        if lectura.temperatura > activa.temperatura_maxima:
            activa.temperatura_maxima = lectura.temperatura
            activa.save(update_fields=['temperatura_maxima'])
        return activa
    return AlertaTermica.objects.create(
        viaje=lectura.viaje,
        tipo=tipo,
        fecha_inicio=inicio,
        temperatura_maxima=lectura.temperatura,
        descripcion=f'Anomalía sostenida desde {inicio:%d-%m-%Y %H:%M}.',
    )


def evaluar_lectura(lectura):
    """Clasifica la lectura y genera o cierra las alertas que correspondan."""
    temperatura = lectura.temperatura

    if RANGO_MIN <= temperatura <= RANGO_MAX:
        # RN-B07: al recuperar el rango normal se cierra la anomalía activa, de modo
        # que una anomalía posterior pueda generar una nueva alerta.
        AlertaTermica.objects.filter(
            viaje=lectura.viaje, estado=AlertaTermica.Estado.ACTIVA
        ).update(estado=AlertaTermica.Estado.RESUELTA, fecha_resolucion=lectura.fecha_hora)
        estado = LecturaTemperatura.Estado.NORMAL
    else:
        estado = LecturaTemperatura.Estado.DESVIACION

    if temperatura > UMBRAL_ALERTA:
        inicio = inicio_anomalia(lectura.viaje, UMBRAL_ALERTA, lectura.fecha_hora)
        if inicio and (lectura.fecha_hora - inicio) > timedelta(minutes=MINUTOS_PERSISTENCIA):
            estado = LecturaTemperatura.Estado.ALERTA
            asegurar_alerta(lectura, AlertaTermica.Tipo.ALERTA, inicio)

    if temperatura > UMBRAL_RUPTURA:
        inicio = inicio_anomalia(lectura.viaje, UMBRAL_RUPTURA, lectura.fecha_hora)
        if inicio and (lectura.fecha_hora - inicio) > timedelta(minutes=MINUTOS_PERSISTENCIA):
            estado = LecturaTemperatura.Estado.RUPTURA
            asegurar_alerta(lectura, AlertaTermica.Tipo.RUPTURA, inicio)

    lectura.estado = estado
    lectura.save(update_fields=['estado'])
    return lectura


def _acotar(queryset, viajes):
    """Limita a los viajes indicados; `None` significa sin restricción."""
    return queryset if viajes is None else queryset.filter(viaje__in=viajes)


def resumen_global(viajes=None):
    agregado = _acotar(LecturaTemperatura.objects.all(), viajes).aggregate(
        promedio=Avg('temperatura'), total=Count('id')
    )
    alertas = _acotar(AlertaTermica.objects.all(), viajes)
    return {
        'temperatura_promedio': float(agregado['promedio']) if agregado['promedio'] is not None else None,
        'lecturas_total': agregado['total'],
        'alertas_activas': alertas.filter(estado=AlertaTermica.Estado.ACTIVA).count(),
        'alertas_total': alertas.count(),
    }


def resumen_por_viaje(viajes=None):
    return list(
        _acotar(LecturaTemperatura.objects.all(), viajes)
        .values('viaje_id', 'viaje__camion__patente')
        .annotate(promedio=Avg('temperatura'), lecturas=Count('id'))
        .order_by('viaje_id')
    )
