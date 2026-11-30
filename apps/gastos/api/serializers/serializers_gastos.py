"""
Serializers de gastos: validan el formato de los datos del gasto,
de la decisión de aprobación y del resumen del presupuesto.
"""

from decimal import Decimal

from rest_framework import serializers

from apps.gastos.models import Gasto
from apps.viajes.models import Viaje
from common.validadores import validar_categoria, validar_texto_corto


class GastosSerializer(serializers.ModelSerializer):
    """
    Esta clase sirve para:
    1. Validar la descripción y la categoría con expresiones regulares.
    2. Exigir un monto decimal mayor que cero.
    3. Dejar el estado de aprobación como solo lectura (lo decide el sistema o el dueño).
    """

    # Id del viaje al que pertenece el gasto
    viaje = serializers.PrimaryKeyRelatedField(queryset=Viaje.objects.all())
    # Descripción con su patrón de texto
    descripcion = serializers.CharField(max_length=200, validators=[validar_texto_corto])
    # Categoría con su patrón (solo letras y espacios)
    categoria = serializers.CharField(max_length=50, validators=[validar_categoria])
    # Monto con dos decimales y mayor que cero
    monto = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=Decimal("0.01"))

    class Meta:
        # Modelo que se serializa
        model = Gasto
        # Campos que se muestran y reciben
        fields = ["id_gasto", "viaje", "descripcion", "categoria", "monto", "fecha", "estado_aprobacion", "activo"]
        # El id, el estado de aprobación y la marca de borrado los controla el sistema
        read_only_fields = ["id_gasto", "estado_aprobacion", "activo"]


class DecisionSerializer(serializers.Serializer):
    """
    Esta clase sirve para validar la decisión del dueño sobre un gasto pendiente.
    """

    # Solo se acepta aprobar o rechazar
    decision = serializers.ChoiceField(choices=[Gasto.APROBADO, Gasto.RECHAZADO])


class CategoriaTotalSerializer(serializers.Serializer):
    """
    Esta clase sirve para dar formato a cada fila del resumen por categoría.
    """

    # Nombre de la categoría
    categoria = serializers.CharField()
    # Suma de los gastos aprobados de esa categoría
    total = serializers.DecimalField(max_digits=14, decimal_places=2)


class ResumenPresupuestoSerializer(serializers.Serializer):
    """
    Esta clase sirve para dar formato a la respuesta del resumen del presupuesto.
    """

    # Id del viaje consultado
    id_viaje = serializers.IntegerField()
    # Presupuesto total del viaje
    presupuesto = serializers.DecimalField(max_digits=14, decimal_places=2)
    # Suma de los gastos aprobados
    total_ejecutado = serializers.DecimalField(max_digits=14, decimal_places=2)
    # Suma de los gastos pendientes de aprobación
    total_pendiente = serializers.DecimalField(max_digits=14, decimal_places=2)
    # Suma de los gastos rechazados
    total_rechazado = serializers.DecimalField(max_digits=14, decimal_places=2)
    # Porcentaje del presupuesto usado
    porcentaje_usado = serializers.DecimalField(max_digits=8, decimal_places=2)
    # True cuando se llegó o superó el 80 % del presupuesto
    alerta = serializers.BooleanField()
    # Cantidad de días del viaje
    dias_viaje = serializers.IntegerField()
    # Gasto aprobado dividido entre los días del viaje
    gasto_promedio_diario = serializers.DecimalField(max_digits=14, decimal_places=2)
    # Totales aprobados agrupados por categoría
    por_categoria = CategoriaTotalSerializer(many=True)
