"""
Serializers de sitios culturales: validan el formato de los datos del sitio.
"""

from rest_framework import serializers

from apps.destinos.models import Destino
from apps.sitios_culturales.models import SitioCultural
from common.validadores import validar_texto_corto


class SitiosCulturalesSerializer(serializers.ModelSerializer):
    """
    Esta clase sirve para:
    1. Validar el nombre del sitio con una expresión regular.
    2. Aceptar solo los cuatro tipos culturales permitidos.
    3. Recibir el destino como un id (la propiedad se comprueba en el servicio).
    """

    # Id del destino al que pertenece el sitio
    destino = serializers.PrimaryKeyRelatedField(queryset=Destino.objects.all())
    # Nombre del sitio con su patrón de texto
    nombre = serializers.CharField(max_length=150, validators=[validar_texto_corto])
    # Tipo: patrimonio, fiesta, gastronomia o tradicion
    tipo = serializers.ChoiceField(choices=SitioCultural.TIPOS)
    # Descripción opcional
    descripcion = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        # Modelo que se serializa
        model = SitioCultural
        # Campos que se muestran y reciben
        fields = ["id_sitio", "destino", "nombre", "tipo", "descripcion", "activo"]
        # El id y la marca de borrado lógico los controla el sistema
        read_only_fields = ["id_sitio", "activo"]
