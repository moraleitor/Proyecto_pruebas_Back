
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

    # Repositorio que usa este servicio.
    clase_repositorio = ActividadesRepository

    def __init__(self, repositorio=None, viajes=None):
        """
        Este método sirve para crear el servicio con el repositorio de actividades
        y el de viajes (necesario para comprobar la propiedad y el estado del viaje).
        """

        # Se inicializa la parte común del servicio.
        super().__init__(repositorio)

        # Repositorio de viajes, reemplazable en las pruebas.
        self.viajes = viajes or ViajesRepository()

    def validar_fecha(self, viaje, fecha):
        """
        Comprueba que la fecha de la actividad esté dentro
        del periodo establecido para el viaje.
        """

        # Se incluyen tanto la fecha inicial como la final.
        # Esto permite realizar actividades el primer y último día.
        if not (viaje.fecha_inicio <= fecha <= viaje.fecha_fin):
            raise ValueError(
                "La fecha de la actividad debe estar dentro de las fechas del viaje."
            )

    def crear(self, usuario, **datos):
        """
        Crea una actividad dentro de un viaje del usuario.
        """

        # Se comprueba que el viaje exista, esté activo
        # y pertenezca al usuario autenticado.
        viaje = self.exigir_propio(
            self.viajes,
            usuario,
            datos["viaje"],
            "El viaje no existe o no te pertenece."
        )

        # No se permite registrar nuevas actividades
        # en viajes finalizados o cancelados.
        if viaje.estado in Viaje.ESTADOS_CERRADOS:
            raise ValueError(
                "No se pueden crear actividades en un viaje finalizado o cancelado."
            )

        # Se valida la fecha antes de almacenar la actividad.
        self.validar_fecha(viaje, datos["fecha"])

        # El repositorio guarda la actividad.
        return self.repositorio.crear(**datos)

    def actualizar(self, usuario, id, **datos):
        """
        Modifica una actividad del usuario.
        Devuelve None si la actividad no está disponible
        o no pertenece al usuario.
        """

        # Se busca la actividad actual del usuario.
        existente = self.obtener(usuario, id)

        if existente is None:
            return None

        # Se protege la relación entre la actividad y su viaje.
        # No puede trasladarse, aunque ambos viajes
        # pertenezcan al mismo usuario.
        self.exigir_mismo_padre(
            existente,
            datos,
            "viaje",
            "No se puede mover una actividad a otro viaje."
        )

        # Si no se proporciona una nueva fecha,
        # se utiliza la fecha actualmente almacenada.
        self.validar_fecha(
            existente.viaje,
            datos.get("fecha", existente.fecha)
        )

        # Los cambios se guardan únicamente después
        # de superar las validaciones anteriores.
        return self.repositorio.actualizar(id, **datos)
