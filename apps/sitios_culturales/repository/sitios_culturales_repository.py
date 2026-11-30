"""
Repositorio de sitios culturales: consultas y escritura sobre la tabla Sitio_cultural.
"""

from common.repositorio_base import RepositorioBase
from apps.sitios_culturales.models import SitioCultural


class SitiosCulturalesRepository(RepositorioBase):
    """
    Esta clase sirve para:
    1. Hacer el CRUD de sitios culturales heredando el repositorio base.
    2. Llegar al dueño del sitio pasando por su destino y el viaje de ese destino.
    3. Ocultar los sitios cuyo destino o viaje estén inactivos.
    """

    # Modelo con el que trabaja este repositorio
    modelo = SitioCultural
    # El dueño del sitio es el dueño del viaje de su destino
    ruta_propietario = "destino__viaje__usuario"
    # Se cargan el destino y su viaje junto con el sitio
    relaciones = ("destino", "destino__viaje")
    # Si el destino o el viaje están inactivos, el sitio tampoco se muestra
    padres_activos = ("destino__activo", "destino__viaje__activo")
