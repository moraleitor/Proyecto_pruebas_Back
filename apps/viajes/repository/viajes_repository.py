"""
Repositorio de viajes: consultas y escritura sobre la tabla Viaje.
"""

from common.repositorio_base import RepositorioBase
from apps.viajes.models import Viaje


class ViajesRepository(RepositorioBase):
    """
    Esta clase sirve para:
    1. Hacer el CRUD de viajes heredando las operaciones del repositorio base.
    2. Indicar que el dueño de un viaje es el campo usuario.
    3. Traer el usuario junto con el viaje en una sola consulta.
    """

    # Modelo con el que trabaja este repositorio
    modelo = Viaje
    # El viaje pertenece directamente a un usuario
    ruta_propietario = "usuario"
    # Se carga el usuario junto con el viaje
    relaciones = ("usuario",)
    # Un viaje no depende de otro registro, así que no hay padres que revisar
    padres_activos = ()
