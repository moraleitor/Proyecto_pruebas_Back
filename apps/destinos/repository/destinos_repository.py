"""
Repositorio de destinos: consultas y escritura sobre la tabla Destino.
"""

from common.repositorio_base import RepositorioBase
from apps.destinos.models import Destino


class DestinosRepository(RepositorioBase):
    """
    Esta clase sirve para:
    1. Hacer el CRUD de destinos heredando las operaciones del repositorio base.
    2. Llegar al dueño del destino a través de su viaje.
    3. Ocultar los destinos cuyo viaje esté inactivo.
    """

    # Modelo con el que trabaja este repositorio
    modelo = Destino
    # El dueño del destino es el dueño de su viaje
    ruta_propietario = "viaje__usuario"
    # Se carga el viaje junto con el destino
    relaciones = ("viaje",)
    # Si el viaje está inactivo, el destino tampoco se muestra
    padres_activos = ("viaje__activo",)
