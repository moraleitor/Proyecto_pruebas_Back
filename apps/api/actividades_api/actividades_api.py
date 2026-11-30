"""
API de actividades: rutas HTTP del CRUD de actividades.
"""

from common.api_base import CrudApi
from apps.api.actividades_api.serializers_actividades import ActividadesSerializer
from apps.service.actividades_service.actividades_service import ActividadesService


class ActividadesApi(CrudApi):
    """
    Esta clase sirve para exponer el CRUD de actividades.
    Admite filtrar la lista por viaje: /actividades/?viaje=3
    """

    # Serializer que valida los datos de la actividad
    serializer_class = ActividadesSerializer
    # Servicio con las reglas de negocio de las actividades
    service = ActividadesService()
    # Nombre usado en los mensajes de "no encontrado"
    nombre_recurso = "Actividad"
    # Filtro permitido en el listado
    filtros_permitidos = ("viaje",)
