from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from rest_framework import serializers

from .models import Camion, Carga, Conductor, Ruta, Viaje


class CamionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Camion
        fields = '__all__'


class ConductorSerializer(serializers.ModelSerializer):
    nombre = serializers.CharField(source='usuario.get_full_name', read_only=True)
    username = serializers.CharField(source='usuario.username', read_only=True)

    class Meta:
        model = Conductor
        fields = '__all__'


class RutaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ruta
        fields = '__all__'


class CargaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Carga
        fields = '__all__'

    def validate(self, attrs):
        """Aplica RN-A04 y RN-A07 también cuando la carga se gestiona por /api/cargas/."""
        actual = self.instance.viaje if self.instance else None
        nuevo = attrs.get('viaje', actual)
        cerrados = (Viaje.Estado.FINALIZADO, Viaje.Estado.CANCELADO)
        if actual and actual.estado == Viaje.Estado.FINALIZADO:
            raise serializers.ValidationError('La carga pertenece a un viaje finalizado (RN-A07).')
        if nuevo and nuevo != actual and nuevo.estado in cerrados:
            raise serializers.ValidationError('No se asignan cargas a un viaje finalizado o cancelado.')
        if nuevo:
            peso = attrs.get('peso_kg', self.instance.peso_kg if self.instance else 0)
            otras = nuevo.cargas.exclude(pk=self.instance.pk if self.instance else None)
            total = sum((carga.peso_kg for carga in otras), peso)
            if total > nuevo.camion.capacidad_carga_kg:
                raise serializers.ValidationError(
                    f'El peso total ({total} kg) supera la capacidad del camión '
                    f'({nuevo.camion.capacidad_carga_kg} kg).'
                )
        return attrs


class ViajeSerializer(serializers.ModelSerializer):
    cargas = CargaSerializer(many=True, read_only=True)
    carga_ids = serializers.PrimaryKeyRelatedField(
        queryset=Carga.objects.all(), many=True, write_only=True, required=False
    )
    camion_nombre = serializers.CharField(source='camion.patente', read_only=True)
    conductor_nombre = serializers.CharField(source='conductor.usuario.username', read_only=True)
    ruta_nombre = serializers.CharField(source='ruta.destino', read_only=True)
    peso_total = serializers.SerializerMethodField()

    class Meta:
        model = Viaje
        fields = [
            'id', 'camion', 'conductor', 'ruta', 'estado',
            'fecha_programada', 'fecha_inicio', 'fecha_fin',
            'cargas', 'carga_ids', 'camion_nombre', 'conductor_nombre',
            'ruta_nombre', 'peso_total',
        ]

    def get_peso_total(self, obj):
        return obj.peso_total_cargas()

    def _validar_transicion(self, attrs):
        instance = self.instance
        if instance is None:
            estado = attrs.get('estado', Viaje.Estado.PROGRAMADO)
            if estado not in (Viaje.Estado.PROGRAMADO, Viaje.Estado.CANCELADO):
                raise serializers.ValidationError('Un viaje nuevo debe iniciar en Programado.')
            return
        actual = instance.estado
        nuevo = attrs.get('estado', actual)
        if actual in (Viaje.Estado.FINALIZADO, Viaje.Estado.CANCELADO):
            raise serializers.ValidationError(
                'Un viaje finalizado o cancelado no puede cambiar de estado (RN-A06/RN-A07).'
            )
        if actual == Viaje.Estado.PROGRAMADO and nuevo not in (
            Viaje.Estado.PROGRAMADO, Viaje.Estado.EN_CURSO, Viaje.Estado.CANCELADO
        ):
            raise serializers.ValidationError('Transición inválida desde Programado.')
        if actual == Viaje.Estado.EN_CURSO and nuevo != Viaje.Estado.FINALIZADO:
            raise serializers.ValidationError('Un viaje en curso solo puede pasar a Finalizado.')

    def _aplicar_cargas(self, viaje, cargas):
        for carga in cargas:
            if carga.viaje_id and carga.viaje_id != viaje.id:
                raise serializers.ValidationError(
                    f'La carga {carga.id} ya está asignada a otro viaje.'
                )
            carga.viaje = viaje
            carga.save(update_fields=['viaje'])

    def _validar_reglas(self, viaje):
        try:
            viaje.full_clean()
        except DjangoValidationError as exc:
            raise serializers.ValidationError({'detalle': exc.messages})

    def validate(self, attrs):
        self._validar_transicion(attrs)
        return attrs

    # Las reglas se validan después de guardar: la transacción deshace todo si fallan.
    @transaction.atomic
    def create(self, validated_data):
        cargas = validated_data.pop('carga_ids', [])
        viaje = Viaje(**validated_data)
        viaje.save()
        self._aplicar_cargas(viaje, cargas)
        self._validar_reglas(viaje)
        return viaje

    @transaction.atomic
    def update(self, instance, validated_data):
        cargas = validated_data.pop('carga_ids', None)
        for atributo, valor in validated_data.items():
            setattr(instance, atributo, valor)
        instance.save()
        if cargas is not None:
            Carga.objects.filter(viaje=instance).update(viaje=None)
            self._aplicar_cargas(instance, cargas)
        self._validar_reglas(instance)
        return instance
