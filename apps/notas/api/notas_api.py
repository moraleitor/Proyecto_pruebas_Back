"""
API de notas: rutas HTTP del CRUD de notas y pendientes.
"""

from common.api_base import CrudApi
from apps.notas.api.serializers.serializers_notas import NotasSerializer
from apps.notas.service.notas_service import NotasService


class NotasApi(CrudApi):
    """
    Esta clase sirve para exponer el CRUD de notas y pendientes.
    Admite filtrar la lista por viaje: /notas/?viaje=3
    """

    # Serializer que valida los datos de la nota
    serializer_class = NotasSerializer
    # Servicio con las reglas de negocio de las notas
    service = NotasService()
    # Nombre usado en los mensajes de "no encontrado"
    nombre_recurso = "Nota"
    # Filtro permitido en el listado
    filtros_permitidos = ("viaje",)
