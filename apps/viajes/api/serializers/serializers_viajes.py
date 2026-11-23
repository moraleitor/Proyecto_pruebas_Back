# Hace las validaciones y limpieza de datos (no reglas de negocio)

from rest_framework import serializers
from apps.viajes.models import Viaje
from apps.usuarios.models import Usuario
from apps.destinos.models import Destino


class ViajesSerializer(serializers.ModelSerializer):
    usuario = serializers.PrimaryKeyRelatedField(queryset=Usuario.objects.all())
    destino = serializers.PrimaryKeyRelatedField(queryset=Destino.objects.all())

    class Meta:
        model = Viaje
        fields = [
            "viaje_id",
            "viaje_titulo",
            "viaje_fecha_inicio",
            "viaje_fecha_fin",
            "viaje_presupuesto",
            "viaje_estado",
            "usuario",
            "destino",
        ]
