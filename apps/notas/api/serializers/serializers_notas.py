# Hace las validaciones y limpieza de datos (no reglas de negocio)

from rest_framework import serializers
from apps.notas.models import Nota
from apps.viajes.models import Viaje


class NotasSerializer(serializers.ModelSerializer):
    viaje = serializers.PrimaryKeyRelatedField(queryset=Viaje.objects.all())

    class Meta:
        model = Nota
        fields = [
            "nota_id",
            "nota_titulo",
            "nota_contenido",
            "nota_estado",
            "viaje",
        ]
