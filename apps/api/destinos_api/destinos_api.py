"""
API de destinos: rutas HTTP del CRUD de destinos.
"""

from common.api_base import CrudApi
from apps.api.destinos_api.serializers_destinos import DestinosSerializer
from apps.service.destinos_service.destinos_service import DestinosService


class DestinosApi(CrudApi):
    """
    Esta clase sirve para exponer el CRUD de destinos.
    Admite filtrar la lista por viaje: /destinos/?viaje=3
    """

    # Serializer que valida los datos del destino
    serializer_class = DestinosSerializer
    # Servicio con las reglas de negocio de los destinos
    service = DestinosService()
    # Nombre usado en los mensajes de "no encontrado"
    nombre_recurso = "Destino"
    # Filtro permitido en el listado
    filtros_permitidos = ("viaje",)
