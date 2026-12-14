"""
API de sitios culturales: rutas HTTP del CRUD de sitios culturales.
"""

from common.api_base import CrudApi
from apps.api.sitios_culturales_api.serializers_sitios_culturales import SitiosCulturalesSerializer
from apps.service.sitios_culturales_service.sitios_culturales_service import SitiosCulturalesService


class SitiosCulturalesApi(CrudApi):
    """
    Esta clase sirve para exponer el CRUD de sitios culturales.
    Admite filtrar la lista por destino: /sitios_culturales/?destino=2
    """

    # Serializer que valida los datos del sitio
    serializer_class = SitiosCulturalesSerializer
    # Servicio con las reglas de negocio de los sitios culturales
    service = SitiosCulturalesService()
    # Nombre usado en los mensajes de "no encontrado"
    nombre_recurso = "Sitio cultural"
    # Filtro permitido en el listado establecido
    filtros_permitidos = ("destino",)
