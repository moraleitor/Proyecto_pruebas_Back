# Hace las validaciones y limpieza de datos (no reglas de negocio)

from rest_framework import serializers
from apps.sitios_culturales.models import SitioCultural
from apps.destinos.models import Destino


class SitiosCulturalesSerializer(serializers.ModelSerializer):
    destino = serializers.PrimaryKeyRelatedField(queryset=Destino.objects.all())

    class Meta:
        model = SitioCultural
        fields = [
            "sitio_id",
            "sitio_nombre",
            "sitio_tipo",
            "sitio_direccion",
            "sitio_estado",
            "destino",
        ]
