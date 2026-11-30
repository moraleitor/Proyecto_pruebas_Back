"""
Serializers de notas: validan el formato de los datos de la nota.
"""

from rest_framework import serializers

from apps.notas.models import Nota
from apps.viajes.models import Viaje


class NotasSerializer(serializers.ModelSerializer):
    """
    Esta clase sirve para:
    1. Validar que el contenido de la nota no venga vacío.
    2. Aceptar los indicadores es_pendiente y completada.
    3. Recibir el viaje como un id (la propiedad se comprueba en el servicio).
    """

    # Id del viaje al que pertenece la nota
    viaje = serializers.PrimaryKeyRelatedField(queryset=Viaje.objects.all())
    # Contenido de la nota (máximo 2000 caracteres)
    contenido = serializers.CharField(max_length=2000)

    class Meta:
        # Modelo que se serializa
        model = Nota
        # Campos que se muestran y reciben
        fields = ["id_nota", "viaje", "contenido", "es_pendiente", "completada", "activo"]
        # El id y la marca de borrado lógico los controla el sistema
        read_only_fields = ["id_nota", "activo"]
