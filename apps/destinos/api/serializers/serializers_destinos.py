"""
Serializers de destinos: validan el formato de los datos del destino.
"""

from rest_framework import serializers

from apps.destinos.models import Destino
from apps.viajes.models import Viaje
from common.validadores import validar_texto_corto


class DestinosSerializer(serializers.ModelSerializer):
    """
    Esta clase sirve para:
    1. Validar el nombre del destino con una expresión regular.
    2. Validar que las coordenadas estén dentro de los rangos geográficos.
    3. Recibir el viaje como un id (la propiedad se comprueba en el servicio).
    """

    # Id del viaje al que pertenece el destino
    viaje = serializers.PrimaryKeyRelatedField(queryset=Viaje.objects.all())
    # Nombre del destino con su patrón de texto
    nombre = serializers.CharField(max_length=150, validators=[validar_texto_corto])
    # Latitud opcional entre -90 y 90
    latitud = serializers.DecimalField(
        max_digits=9, decimal_places=6, min_value=-90, max_value=90, required=False, allow_null=True
    )
    # Longitud opcional entre -180 y 180
    longitud = serializers.DecimalField(
        max_digits=9, decimal_places=6, min_value=-180, max_value=180, required=False, allow_null=True
    )

    class Meta:
        # Modelo que se serializa
        model = Destino
        # Campos que se muestran y reciben
        fields = ["id_destino", "viaje", "nombre", "latitud", "longitud", "activo"]
        # El id y la marca de borrado lógico los controla el sistema
        read_only_fields = ["id_destino", "activo"]
