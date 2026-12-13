from rest_framework import serializers

from .models import AlertaTermica, LecturaTemperatura
from .services import evaluar_lectura


class LecturaTemperaturaSerializer(serializers.ModelSerializer):
    camion_patente = serializers.CharField(source='viaje.camion.patente', read_only=True)

    class Meta:
        model = LecturaTemperatura
        fields = [
            'id', 'viaje', 'temperatura', 'fecha_hora', 'estado',
            'camion_patente', 'creado_en',
        ]
        read_only_fields = ['estado', 'creado_en']

    def create(self, validated_data):
        lectura = LecturaTemperatura.objects.create(**validated_data)
        return evaluar_lectura(lectura)


class AlertaTermicaSerializer(serializers.ModelSerializer):
    camion_patente = serializers.CharField(source='viaje.camion.patente', read_only=True)

    class Meta:
        model = AlertaTermica
        fields = [
            'id', 'viaje', 'camion_patente', 'tipo', 'estado', 'fecha_inicio',
            'fecha_resolucion', 'temperatura_maxima', 'descripcion',
        ]
        read_only_fields = ['fecha_inicio', 'temperatura_maxima', 'descripcion']
