"""
API de viajes: rutas HTTP del CRUD de viajes.
"""

from common.api_base import CrudApi
from apps.api.viajes_api.serializers_viajes import ViajesSerializer
from apps.service.viajes_service.viajes_service import ViajesService


class ViajesApi(CrudApi):
    """
    Esta clase sirve para exponer el CRUD de viajes:
    GET lista o detalle, POST crea, PUT/PATCH actualiza y DELETE desactiva.
    """

    # Serializer que valida los datos del viaje
    serializer_class = ViajesSerializer
    # Servicio con las reglas de negocio de los viajes
    service = ViajesService()
    # Nombre usado en los mensajes de "no encontrado"
    nombre_recurso = "Viaje"
