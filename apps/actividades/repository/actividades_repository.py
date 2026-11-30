"""
Repositorio de actividades: consultas y escritura sobre la tabla Actividad.
"""

from common.repositorio_base import RepositorioBase
from apps.actividades.models import Actividad


class ActividadesRepository(RepositorioBase):
    """
    Esta clase sirve para:
    1. Hacer el CRUD de actividades heredando las operaciones del repositorio base.
    2. Llegar al dueño de la actividad a través de su viaje.
    3. Ocultar las actividades cuyo viaje esté inactivo.
    """

    # Modelo con el que trabaja este repositorio
    modelo = Actividad
    # El dueño de la actividad es el dueño de su viaje
    ruta_propietario = "viaje__usuario"
    # Se carga el viaje junto con la actividad
    relaciones = ("viaje",)
    # Si el viaje está inactivo, la actividad tampoco se muestra
    padres_activos = ("viaje__activo",)
