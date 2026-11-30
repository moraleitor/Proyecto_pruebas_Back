"""
Repositorio de gastos: consultas y escritura sobre la tabla Gasto,
incluyendo las sumas que necesita el seguimiento del presupuesto.
"""

from decimal import Decimal

from django.db.models import Sum  # función de agregación que suma una columna

from common.repositorio_base import RepositorioBase
from apps.gastos.models import Gasto


class GastosRepository(RepositorioBase):
    """
    Esta clase sirve para:
    1. Hacer el CRUD de gastos heredando las operaciones del repositorio base.
    2. Sumar los gastos de un viaje según su estado de aprobación.
    3. Sumar los gastos aprobados de un viaje por categoría.
    """

    # Modelo con el que trabaja este repositorio
    modelo = Gasto
    # El dueño del gasto es el dueño de su viaje
    ruta_propietario = "viaje__usuario"
    # Se carga el viaje junto con el gasto
    relaciones = ("viaje",)
    # Si el viaje está inactivo, el gasto tampoco se muestra
    padres_activos = ("viaje__activo",)

    def sumar_por_estado(self, id_viaje, estado, excluir_id=None):
        """
        Este método sirve para sumar los montos de los gastos activos de un viaje
        que tengan cierto estado. Se puede excluir un gasto (útil al editarlo).
        Devuelve 0 cuando no hay gastos.
        """
        # Se parte de los gastos activos del viaje con el estado pedido
        consulta = Gasto.objects.filter(viaje_id=id_viaje, activo=True, estado_aprobacion=estado)
        # Si se indicó un gasto a excluir, se saca de la suma
        if excluir_id is not None:
            consulta = consulta.exclude(pk=excluir_id)
        # aggregate devuelve un diccionario con la suma; puede ser None si no hay filas
        total = consulta.aggregate(total=Sum("monto"))["total"]
        # Si no había gastos, el total es cero
        return total or Decimal("0")

    def sumar_por_categoria(self, id_viaje, estado):
        """
        Este método sirve para obtener, por cada categoría, la suma de los gastos
        activos de un viaje que tengan cierto estado.
        """
        # values + annotate agrupa por categoría y suma los montos de cada grupo
        filas = (
            Gasto.objects.filter(viaje_id=id_viaje, activo=True, estado_aprobacion=estado)
            .values("categoria")
            .annotate(total=Sum("monto"))
            .order_by("categoria")
        )
        # Se devuelve una lista de diccionarios {categoria, total}
        return list(filas)
