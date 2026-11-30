"""
Servicio de viajes: reglas de negocio de fechas, presupuesto y estados.
"""

from decimal import Decimal

from common.servicio_base import ServicioBase
from apps.models import Viaje
from apps.repository.viajes_repository.viajes_repository import ViajesRepository


class ViajesService(ServicioBase):
    """
    Esta clase sirve para:
    1. Crear viajes validando que las fechas y el presupuesto sean coherentes.
    2. Controlar el avance del estado: planeado, en curso y finalizado (o cancelado).
    3. Heredar del servicio base las consultas y el borrado lógico.
    """

    # Repositorio que usa este servicio
    clase_repositorio = ViajesRepository

    # Cambios de estado permitidos: de cada estado, a cuáles se puede pasar
    TRANSICIONES = {
        Viaje.PLANEADO: {Viaje.EN_CURSO, Viaje.CANCELADO},
        Viaje.EN_CURSO: {Viaje.FINALIZADO, Viaje.CANCELADO},
        Viaje.FINALIZADO: set(),
        Viaje.CANCELADO: set(),
    }

    def validar_datos(self, fecha_inicio, fecha_fin, presupuesto):
        """
        Este método sirve para comprobar las reglas de fechas y presupuesto.
        Lanza ValueError si alguna no se cumple.
        """
        # La fecha final no puede ser anterior a la inicial
        if fecha_fin < fecha_inicio:
            raise ValueError("La fecha final no puede ser anterior a la fecha inicial.")
        # El presupuesto no puede ser negativo
        if presupuesto < Decimal("0"):
            raise ValueError("El presupuesto no puede ser negativo.")

    def crear(self, usuario, **datos):
        """
        Este método sirve para crear un viaje del usuario autenticado.
        Todo viaje nuevo empieza en estado planeado.
        """
        # Si el cliente intenta crear el viaje con otro estado, se rechaza
        if datos.get("estado", Viaje.PLANEADO) != Viaje.PLANEADO:
            raise ValueError("Un viaje nuevo siempre inicia en estado planeado.")
        # Se validan fechas y presupuesto
        self.validar_datos(datos["fecha_inicio"], datos["fecha_fin"], datos.get("presupuesto", Decimal("0")))
        # Se quita el estado de los datos para fijarlo explícitamente al guardar
        datos.pop("estado", None)
        # El repositorio guarda el viaje asociado al usuario
        return self.repositorio.crear(usuario=usuario, estado=Viaje.PLANEADO, **datos)

    def actualizar(self, usuario, id, **datos):
        """
        Este método sirve para modificar un viaje del usuario.
        Devuelve None si el viaje no existe o no es suyo.
        """
        # Se busca el viaje actual del usuario
        existente = self.obtener(usuario, id)
        if existente is None:
            return None
        # Se combinan los datos nuevos con los actuales para validar el resultado final
        fecha_inicio = datos.get("fecha_inicio", existente.fecha_inicio)
        fecha_fin = datos.get("fecha_fin", existente.fecha_fin)
        presupuesto = datos.get("presupuesto", existente.presupuesto)
        # Se revisan las reglas de fechas y presupuesto con los valores finales
        self.validar_datos(fecha_inicio, fecha_fin, presupuesto)
        # Si se pidió un estado distinto del actual, debe ser una transición permitida
        nuevo_estado = datos.get("estado")
        if nuevo_estado and nuevo_estado != existente.estado:
            if nuevo_estado not in self.TRANSICIONES[existente.estado]:
                raise ValueError(
                    f"No se puede pasar el viaje de '{existente.estado}' a '{nuevo_estado}'."
                )
        # El repositorio guarda los cambios
        return self.repositorio.actualizar(id, **datos)
