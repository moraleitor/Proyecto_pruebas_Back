"""
Servicio de actividades: reglas de negocio del itinerario.
"""

from common.servicio_base import ServicioBase
from apps.repository.actividades_repository.actividades_repository import ActividadesRepository
from apps.models import Viaje
from apps.repository.viajes_repository.viajes_repository import ViajesRepository


class ActividadesService(ServicioBase):
    """
    Esta clase sirve para:
    1. Crear actividades solo en viajes del usuario que no estén finalizados ni cancelados.
    2. Exigir que la fecha de la actividad esté dentro de las fechas del viaje.
    3. Impedir que una actividad se mueva a otro viaje.
    """

    # Repositorio que usa este servicio
    clase_repositorio = ActividadesRepository

    def __init__(self, repositorio=None, viajes=None):
        """
        Este método sirve para crear el servicio con el repositorio de actividades
        y el de viajes (necesario para comprobar la propiedad y el estado del viaje).
        """
        # Se inicializa la parte común del servicio
        super().__init__(repositorio)
        # Repositorio de viajes, reemplazable en las pruebas
        self.viajes = viajes or ViajesRepository()

    def validar_fecha(self, viaje, fecha):
        """
        Este método sirve para comprobar que la fecha esté dentro del periodo del viaje.
        """
        # La fecha debe estar entre el inicio y el fin del viaje, ambos incluidos
        if not (viaje.fecha_inicio <= fecha <= viaje.fecha_fin):
            raise ValueError("La fecha de la actividad debe estar dentro de las fechas del viaje.")

    def crear(self, usuario, **datos):
        """
        Este método sirve para crear una actividad dentro de un viaje del usuario.
        """
        # El viaje debe existir, estar activo y ser del usuario
        viaje = self.exigir_propio(self.viajes, usuario, datos["viaje"], "El viaje no existe o no te pertenece.")
        # No se crean actividades en viajes terminados o cancelados
        if viaje.estado in Viaje.ESTADOS_CERRADOS:
            raise ValueError("No se pueden crear actividades en un viaje finalizado o cancelado.")
        # La fecha debe caer dentro del periodo del viaje
        self.validar_fecha(viaje, datos["fecha"])
        # El repositorio guarda la actividad
        return self.repositorio.crear(**datos)

    def actualizar(self, usuario, id, **datos):
        """
        Este método sirve para modificar una actividad del usuario.
        Devuelve None si la actividad no existe o no es suya.
        """
        # Se busca la actividad actual del usuario
        existente = self.obtener(usuario, id)
        if existente is None:
            return None
        # La actividad no puede cambiarse de viaje
        self.exigir_mismo_padre(existente, datos, "viaje", "No se puede mover una actividad a otro viaje.")
        # Se valida la fecha final (la nueva o, si no viene, la actual)
        self.validar_fecha(existente.viaje, datos.get("fecha", existente.fecha))
        # El repositorio guarda los cambios
        return self.repositorio.actualizar(id, **datos)
