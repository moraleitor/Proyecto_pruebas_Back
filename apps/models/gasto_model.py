"""
Modelo de la tabla Gasto: el dinero que se gasta durante un viaje.
"""

from django.db import models

from apps.models.viaje_model import Viaje


class Gasto(models.Model):
    """
    Esta clase sirve para:
    1. Representar la tabla Gasto (N:1 con Viaje).
    2. Guardar la descripción, la categoría, el monto, la fecha y el estado de aprobación.
    3. Permitir el borrado lógico con el campo activo.
    """

    # Estados de aprobación de un gasto
    PENDIENTE = "pendiente"
    APROBADO = "aprobado"
    RECHAZADO = "rechazado"

    # Lista de opciones que Django muestra y valida (valor guardado, texto legible)
    ESTADOS_APROBACION = [
        (PENDIENTE, "Pendiente"),
        (APROBADO, "Aprobado"),
        (RECHAZADO, "Rechazado"),
    ]

    # Clave primaria de la tabla
    id_gasto = models.AutoField(primary_key=True)
    # Viaje al que pertenece el gasto; la columna se llama id_viaje
    viaje = models.ForeignKey(
        Viaje, on_delete=models.CASCADE, related_name="gastos", db_column="id_viaje"
    )
    # Descripción corta del gasto
    descripcion = models.CharField(max_length=200)
    # Categoría del gasto (comida, transporte, hospedaje...)
    categoria = models.CharField(max_length=50)
    # Valor del gasto (decimal para no perder precisión en dinero)
    monto = models.DecimalField(max_digits=12, decimal_places=2)
    # Día en que se hizo el gasto
    fecha = models.DateField()
    # Estado de aprobación: solo los aprobados suman al total ejecutado
    estado_aprobacion = models.CharField(
        max_length=10, choices=ESTADOS_APROBACION, default=APROBADO
    )
    # Marca de borrado lógico
    activo = models.BooleanField(default=True)

    class Meta:
        # Nombre de la tabla en PostgreSQL, igual al del diagrama relacional
        db_table = "gasto"

    def __str__(self):
        """
        Este método sirve para mostrar el gasto como texto en el panel de administración.
        """
        # Se muestra la descripción del gasto
        return self.descripcion
