# Hace las validaciones y limpieza de datos (no reglas de negocio)

from rest_framework import serializers
from apps.gastos.models import Gasto
from apps.viajes.models import Viaje


class GastosSerializer(serializers.ModelSerializer):
    viaje = serializers.PrimaryKeyRelatedField(queryset=Viaje.objects.all())

    class Meta:
        model = Gasto
        fields = [
            "gasto_id",
            "gasto_concepto",
            "gasto_monto",
            "gasto_fecha",
            "gasto_estado",
            "viaje",
        ]
