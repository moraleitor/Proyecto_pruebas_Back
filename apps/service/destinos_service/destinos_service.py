"""
Servicio de destinos: reglas de negocio de los lugares de un viaje.
"""

from decimal import Decimal

from common.servicio_base import ServicioBase
from apps.repository.destinos_repository.destinos_repository import DestinosRepository
from apps.repository.viajes_repository.viajes_repository import ViajesRepository


class DestinosService(ServicioBase):
    """
    Esta clase sirve para:
    1. Crear destinos solo dentro de viajes que pertenezcan al usuario.
    2. Validar que las coordenadas estén en rangos reales.
    3. Impedir que un destino se mueva a otro viaje.
    """

    # Repositorio que usa este servicio
    clase_repositorio = DestinosRepository

    def __init__(self, repositorio=None, viajes=None):
        """
        Este método sirve para crear el servicio con el repositorio de destinos
        y el de viajes (necesario para comprobar la propiedad del viaje).
        """
        # Se inicializa la parte común del servicio
        super().__init__(repositorio)
        # Repositorio de viajes, reemplazable en las pruebas
        self.viajes = viajes or ViajesRepository()

    def validar_coordenadas(self, latitud, longitud):
        """
        Este método sirve para comprobar que latitud y longitud estén en rango.
        La latitud va de -90 a 90 y la longitud de -180 a 180.
        """
        # Solo se revisa la latitud si se envió
        if latitud is not None and not (Decimal("-90") <= latitud <= Decimal("90")):
            raise ValueError("La latitud debe estar entre -90 y 90.")
        # Solo se revisa la longitud si se envió
        if longitud is not None and not (Decimal("-180") <= longitud <= Decimal("180")):
            raise ValueError("La longitud debe estar entre -180 y 180.")

    def crear(self, usuario, **datos):
        """
        Este método sirve para crear un destino dentro de un viaje del usuario.
        """
        # El viaje debe existir, estar activo y ser del usuario
        self.exigir_propio(self.viajes, usuario, datos["viaje"], "El viaje no existe o no te pertenece.")
        # Las coordenadas, si vienen, deben ser válidas
        self.validar_coordenadas(datos.get("latitud"), datos.get("longitud"))
        # El repositorio guarda el destino
        return self.repositorio.crear(**datos)

    def actualizar(self, usuario, id, **datos):
        """
        Este método sirve para modificar un destino del usuario.
        Devuelve None si el destino no existe o no es suyo.
        """
        # Se busca el destino actual del usuario
        existente = self.obtener(usuario, id)
        if existente is None:
            return None
        # El destino no puede cambiarse de viaje
        self.exigir_mismo_padre(existente, datos, "viaje", "No se puede mover un destino a otro viaje.")
        # Se validan las coordenadas finales (las nuevas o, si no vienen, las actuales)
        self.validar_coordenadas(
            datos.get("latitud", existente.latitud), datos.get("longitud", existente.longitud)
        )
        # El repositorio guarda los cambios
        return self.repositorio.actualizar(id, **datos)
