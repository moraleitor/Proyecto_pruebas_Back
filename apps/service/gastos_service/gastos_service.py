"""
Servicio de gastos: seguimiento del presupuesto y flujo de aprobación.

Reglas principales del proyecto:
- Un gasto que haría superar el presupuesto queda pendiente de aprobación.
- Solo el propietario del viaje puede aprobar o rechazar un gasto pendiente.
- Solo los gastos aprobados suman al total ejecutado.
- Se avisa (alerta) cuando el total ejecutado llega al 80 % del presupuesto.
"""

from decimal import ROUND_HALF_UP, Decimal

from common.servicio_base import ServicioBase
from apps.models import Gasto
from apps.repository.gastos_repository.gastos_repository import GastosRepository
from apps.models import Viaje
from apps.repository.viajes_repository.viajes_repository import ViajesRepository


class GastosService(ServicioBase):
    """
    Esta clase sirve para:
    1. Registrar gastos decidiendo si quedan aprobados o pendientes según el presupuesto.
    2. Aprobar o rechazar los gastos pendientes (solo el dueño del viaje).
    3. Calcular el resumen del presupuesto: total, porcentaje, alerta, categorías y promedio diario.
    """

    # Repositorio que usa este servicio
    clase_repositorio = GastosRepository

    # Porcentaje del presupuesto a partir del cual se muestra la alerta
    UMBRAL_ALERTA = Decimal("80")

    # Dos decimales: formato con el que se redondean los valores de dinero y porcentaje
    DOS_DECIMALES = Decimal("0.01")

    def __init__(self, repositorio=None, viajes=None):
        """
        Este método sirve para crear el servicio con el repositorio de gastos
        y el de viajes (necesario para conocer el presupuesto y el dueño).
        """
        # Se inicializa la parte común del servicio
        super().__init__(repositorio)
        # Repositorio de viajes, reemplazable en las pruebas
        self.viajes = viajes or ViajesRepository()

    # ------------------------- Reglas internas -------------------------

    def validar_monto(self, monto):
        """
        Este método sirve para comprobar que el monto sea mayor que cero.
        """
        # Un gasto de cero o negativo no tiene sentido
        if monto <= Decimal("0"):
            raise ValueError("El monto del gasto debe ser mayor que cero.")

    def estado_segun_presupuesto(self, viaje, monto, excluir_id=None):
        """
        Este método sirve para decidir el estado de un gasto: si sumarlo a lo ya
        aprobado supera el presupuesto queda pendiente; si no, queda aprobado.
        """
        # Total ya aprobado en el viaje (sin contar el gasto que se está editando)
        aprobado = self.repositorio.sumar_por_estado(viaje.pk, Gasto.APROBADO, excluir_id)
        # Si con este gasto se pasa del presupuesto, requiere aprobación del dueño
        if aprobado + monto > viaje.presupuesto:
            return Gasto.PENDIENTE
        # Si cabe en el presupuesto, queda aprobado automáticamente
        return Gasto.APROBADO

    # ------------------------- Crear y actualizar -------------------------

    def crear(self, usuario, **datos):
        """
        Este método sirve para registrar un gasto en un viaje del usuario.
        """
        # El viaje debe existir, estar activo y ser del usuario
        viaje = self.exigir_propio(self.viajes, usuario, datos["viaje"], "El viaje no existe o no te pertenece.")
        # No se registran gastos en viajes terminados o cancelados
        if viaje.estado in Viaje.ESTADOS_CERRADOS:
            raise ValueError("No se pueden registrar gastos en un viaje finalizado o cancelado.")
        # El monto debe ser positivo
        self.validar_monto(datos["monto"])
        # Se define si el gasto queda aprobado o pendiente de aprobación
        datos["estado_aprobacion"] = self.estado_segun_presupuesto(viaje, datos["monto"])
        # El repositorio guarda el gasto
        return self.repositorio.crear(**datos)

    def actualizar(self, usuario, id, **datos):
        """
        Este método sirve para modificar un gasto del usuario.
        Si cambia el monto, el estado se vuelve a calcular contra el presupuesto.
        Devuelve None si el gasto no existe o no es suyo.
        """
        # Se busca el gasto actual del usuario
        existente = self.obtener(usuario, id)
        if existente is None:
            return None
        # El gasto no puede cambiarse de viaje
        self.exigir_mismo_padre(existente, datos, "viaje", "No se puede mover un gasto a otro viaje.")
        # Solo si el monto cambió se revisa de nuevo el presupuesto
        if "monto" in datos and datos["monto"] != existente.monto:
            # El nuevo monto también debe ser positivo
            self.validar_monto(datos["monto"])
            # Un gasto rechazado sigue rechazado; los demás se reevalúan
            if existente.estado_aprobacion != Gasto.RECHAZADO:
                datos["estado_aprobacion"] = self.estado_segun_presupuesto(
                    existente.viaje, datos["monto"], excluir_id=id
                )
        # El repositorio guarda los cambios
        return self.repositorio.actualizar(id, **datos)

    # ------------------------- Aprobación -------------------------

    def decidir(self, usuario, id, decision):
        """
        Este método sirve para que el dueño del viaje apruebe o rechace un gasto pendiente.
        Devuelve None si el gasto no existe o el usuario no es el dueño del viaje.
        """
        # La decisión solo puede ser aprobar o rechazar
        if decision not in (Gasto.APROBADO, Gasto.RECHAZADO):
            raise ValueError("La decisión debe ser 'aprobado' o 'rechazado'.")
        # Al buscar con el usuario, solo el dueño del viaje encuentra el gasto
        gasto = self.obtener(usuario, id)
        if gasto is None:
            return None
        # Solo los gastos pendientes necesitan una decisión
        if gasto.estado_aprobacion != Gasto.PENDIENTE:
            raise ValueError("Solo se pueden aprobar o rechazar gastos pendientes.")
        # Se guarda la decisión del dueño
        return self.repositorio.actualizar(id, estado_aprobacion=decision)

    # ------------------------- Resumen del presupuesto -------------------------

    def resumen_presupuesto(self, usuario, id_viaje):
        """
        Este método sirve para calcular el estado del presupuesto de un viaje:
        total ejecutado, porcentaje usado, alerta, totales por categoría y gasto promedio diario.
        Devuelve None si el viaje no existe o no es del usuario.
        """
        # El viaje debe existir, estar activo y ser del usuario
        viaje = self.viajes.obtener_por_id(id_viaje, usuario.pk)
        if viaje is None:
            return None
        # Totales por estado: solo los aprobados cuentan como ejecutados
        ejecutado = self.repositorio.sumar_por_estado(viaje.pk, Gasto.APROBADO)
        pendiente = self.repositorio.sumar_por_estado(viaje.pk, Gasto.PENDIENTE)
        rechazado = self.repositorio.sumar_por_estado(viaje.pk, Gasto.RECHAZADO)
        # Porcentaje del presupuesto que ya se usó
        if viaje.presupuesto > 0:
            porcentaje = (ejecutado / viaje.presupuesto * 100).quantize(self.DOS_DECIMALES, ROUND_HALF_UP)
        else:
            # Con presupuesto cero, cualquier gasto aprobado equivale a haberlo agotado
            porcentaje = Decimal("100.00") if ejecutado > 0 else Decimal("0.00")
        # Días del viaje contando el primero y el último
        dias = (viaje.fecha_fin - viaje.fecha_inicio).days + 1
        # Gasto promedio por día de viaje
        promedio = (ejecutado / dias).quantize(self.DOS_DECIMALES, ROUND_HALF_UP)
        # Se devuelve todo en un diccionario listo para serializar
        return {
            "id_viaje": viaje.pk,
            "presupuesto": viaje.presupuesto,
            "total_ejecutado": ejecutado,
            "total_pendiente": pendiente,
            "total_rechazado": rechazado,
            "porcentaje_usado": porcentaje,
            "alerta": porcentaje >= self.UMBRAL_ALERTA,
            "dias_viaje": dias,
            "gasto_promedio_diario": promedio,
            "por_categoria": self.repositorio.sumar_por_categoria(viaje.pk, Gasto.APROBADO),
        }
