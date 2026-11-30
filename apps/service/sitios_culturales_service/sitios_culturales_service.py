"""
Servicio de sitios culturales: reglas de negocio de las experiencias culturales.
"""

from common.servicio_base import ServicioBase
from apps.repository.destinos_repository.destinos_repository import DestinosRepository
from apps.models import SitioCultural
from apps.repository.sitios_culturales_repository.sitios_culturales_repository import SitiosCulturalesRepository


class SitiosCulturalesService(ServicioBase):
    """
    Esta clase sirve para:
    1. Crear sitios culturales solo en destinos que pertenezcan al usuario.
    2. Validar que el tipo sea patrimonio, fiesta, gastronomía o tradición.
    3. Impedir que un sitio se mueva a otro destino.
    """

    # Repositorio que usa este servicio
    clase_repositorio = SitiosCulturalesRepository

    def __init__(self, repositorio=None, destinos=None):
        """
        Este método sirve para crear el servicio con el repositorio de sitios
        y el de destinos (necesario para comprobar la propiedad del destino).
        """
        # Se inicializa la parte común del servicio
        super().__init__(repositorio)
        # Repositorio de destinos, reemplazable en las pruebas
        self.destinos = destinos or DestinosRepository()

    def validar_tipo(self, tipo):
        """
        Este método sirve para comprobar que el tipo sea uno de los permitidos.
        """
        # Se arma la lista de valores válidos a partir de las opciones del modelo
        permitidos = [valor for valor, _ in SitioCultural.TIPOS]
        # Si el tipo no está en la lista, se rechaza
        if tipo not in permitidos:
            raise ValueError("El tipo debe ser patrimonio, fiesta, gastronomia o tradicion.")

    def crear(self, usuario, **datos):
        """
        Este método sirve para crear un sitio cultural dentro de un destino del usuario.
        """
        # El destino debe existir, estar activo y ser del usuario
        self.exigir_propio(self.destinos, usuario, datos["destino"], "El destino no existe o no te pertenece.")
        # El tipo debe ser uno de los cuatro permitidos
        self.validar_tipo(datos["tipo"])
        # El repositorio guarda el sitio
        return self.repositorio.crear(**datos)

    def actualizar(self, usuario, id, **datos):
        """
        Este método sirve para modificar un sitio cultural del usuario.
        Devuelve None si el sitio no existe o no es suyo.
        """
        # Se busca el sitio actual del usuario
        existente = self.obtener(usuario, id)
        if existente is None:
            return None
        # El sitio no puede cambiarse de destino
        self.exigir_mismo_padre(existente, datos, "destino", "No se puede mover un sitio a otro destino.")
        # Si se envió un tipo, debe ser válido
        if "tipo" in datos:
            self.validar_tipo(datos["tipo"])
        # El repositorio guarda los cambios
        return self.repositorio.actualizar(id, **datos)
