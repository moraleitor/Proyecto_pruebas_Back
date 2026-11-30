"""
Serializers de viajes: validan el formato de los datos del viaje.
"""

from rest_framework import serializers

from apps.viajes.models import Viaje
from common.validadores import validar_texto_corto


class ViajesSerializer(serializers.ModelSerializer):
    """
    Esta clase sirve para:
    1. Validar el nombre del viaje con una expresión regular.
    2. Validar que el presupuesto sea un decimal positivo.
    3. Definir qué campos se envían y cuáles son solo de lectura.
    """

    # Nombre del viaje con su patrón de texto
    nombre = serializers.CharField(max_length=150, validators=[validar_texto_corto])
    # Presupuesto con dos decimales y sin valores negativos
    presupuesto = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=0, required=False)
    # Estado: se puede enviar al actualizar, para avanzar el viaje
    estado = serializers.ChoiceField(choices=Viaje.ESTADOS, required=False)

    class Meta:
        # Modelo que se serializa
        model = Viaje
        # Campos que se muestran y reciben
        fields = ["id_viaje", "nombre", "fecha_inicio", "fecha_fin", "presupuesto", "estado", "activo"]
        # El id y la marca de borrado lógico los controla el sistema, no el cliente
        read_only_fields = ["id_viaje", "activo"]
