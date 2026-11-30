"""
Servicio de notas: reglas de negocio de las notas y los pendientes.
"""

from common.servicio_base import ServicioBase
from apps.repository.notas_repository.notas_repository import NotasRepository
from apps.repository.viajes_repository.viajes_repository import ViajesRepository


class NotasService(ServicioBase):
    """
    Esta clase sirve para:
    1. Crear notas y pendientes solo en viajes del usuario.
    2. Permitir marcar como completados únicamente los pendientes.
    3. Impedir que una nota se mueva a otro viaje.
    """

    # Repositorio que usa este servicio
    clase_repositorio = NotasRepository

    def __init__(self, repositorio=None, viajes=None):
        """
        Este método sirve para crear el servicio con el repositorio de notas
        y el de viajes (necesario para comprobar la propiedad del viaje).
        """
        # Se inicializa la parte común del servicio
        super().__init__(repositorio)
        # Repositorio de viajes, reemplazable en las pruebas
        self.viajes = viajes or ViajesRepository()

    def validar_completada(self, es_pendiente, completada):
        """
        Este método sirve para comprobar que solo los pendientes se completen.
        """
        # Una nota normal no tiene nada que "completar"
        if completada and not es_pendiente:
            raise ValueError("Solo un pendiente puede marcarse como completado.")

    def crear(self, usuario, **datos):
        """
        Este método sirve para crear una nota o un pendiente en un viaje del usuario.
        """
        # El viaje debe existir, estar activo y ser del usuario
        self.exigir_propio(self.viajes, usuario, datos["viaje"], "El viaje no existe o no te pertenece.")
        # Solo un pendiente puede quedar completado
        self.validar_completada(datos.get("es_pendiente", False), datos.get("completada", False))
        # El repositorio guarda la nota
        return self.repositorio.crear(**datos)

    def actualizar(self, usuario, id, **datos):
        """
        Este método sirve para modificar una nota del usuario o completar un pendiente.
        Devuelve None si la nota no existe o no es suya.
        """
        # Se busca la nota actual del usuario
        existente = self.obtener(usuario, id)
        if existente is None:
            return None
        # La nota no puede cambiarse de viaje
        self.exigir_mismo_padre(existente, datos, "viaje", "No se puede mover una nota a otro viaje.")
        # Se valida el resultado final de es_pendiente y completada
        self.validar_completada(
            datos.get("es_pendiente", existente.es_pendiente),
            datos.get("completada", existente.completada),
        )
        # El repositorio guarda los cambios
        return self.repositorio.actualizar(id, **datos)
