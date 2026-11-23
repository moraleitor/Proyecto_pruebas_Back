# Hace las validaciones y limpieza de datos (no reglas de negocio)

from rest_framework import serializers
from apps.destinos.models import Destino


class DestinosSerializer(serializers.ModelSerializer):

    class Meta:
        model = Destino
        fields = [
            "destino_id",
            "destino_nombre",
            "destino_pais",
            "destino_ciudad",
            "destino_descripcion",
            "destino_estado",
        ]
