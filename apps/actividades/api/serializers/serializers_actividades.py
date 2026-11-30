"""
Serializers de actividades: validan el formato de los datos de la actividad.
"""

from rest_framework import serializers

from apps.actividades.models import Actividad
from apps.viajes.models import Viaje
from common.validadores import validar_texto_corto


class ActividadesSerializer(serializers.ModelSerializer):
    """
    Esta clase sirve para:
    1. Validar el nombre de la actividad con una expresión regular.
    2. Validar el formato de la fecha y de la hora.
    3. Recibir el viaje como un id (la propiedad se comprueba en el servicio).
    """

    # Id del viaje al que pertenece la actividad
    viaje = serializers.PrimaryKeyRelatedField(queryset=Viaje.objects.all())
    # Nombre de la actividad con su patrón de texto
    nombre = serializers.CharField(max_length=150, validators=[validar_texto_corto])
    # Descripción opcional
    descripcion = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        # Modelo que se serializa
        model = Actividad
        # Campos que se muestran y reciben
        fields = ["id_actividad", "viaje", "nombre", "descripcion", "fecha", "hora", "activo"]
        # El id y la marca de borrado lógico los controla el sistema
        read_only_fields = ["id_actividad", "activo"]
