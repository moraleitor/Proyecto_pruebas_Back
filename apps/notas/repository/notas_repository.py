"""
Repositorio de notas: consultas y escritura sobre la tabla Nota.
"""

from common.repositorio_base import RepositorioBase
from apps.notas.models import Nota


class NotasRepository(RepositorioBase):
    """
    Esta clase sirve para:
    1. Hacer el CRUD de notas heredando las operaciones del repositorio base.
    2. Llegar al dueño de la nota a través de su viaje.
    3. Ocultar las notas cuyo viaje esté inactivo.
    """

    # Modelo con el que trabaja este repositorio
    modelo = Nota
    # El dueño de la nota es el dueño de su viaje
    ruta_propietario = "viaje__usuario"
    # Se carga el viaje junto con la nota
    relaciones = ("viaje",)
    # Si el viaje está inactivo, la nota tampoco se muestra
    padres_activos = ("viaje__activo",)
