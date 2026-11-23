# Hace las validaciones y limpieza de datos (no reglas de negocio)

from rest_framework import serializers
from apps.actividades.models import Actividad
from apps.viajes.models import Viaje


class ActividadesSerializer(serializers.ModelSerializer):
    viaje = serializers.PrimaryKeyRelatedField(queryset=Viaje.objects.all())

    class Meta:
        model = Actividad
        fields = [
            "actividad_id",
            "actividad_nombre",
            "actividad_descripcion",
            "actividad_fecha",
            "actividad_estado",
            "viaje",
        ]
