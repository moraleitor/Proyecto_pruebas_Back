"""
Modelo de la tabla Viaje: es el centro de TravelMate, porque destinos,
actividades, gastos y notas cuelgan de un viaje.
"""

from django.conf import settings
from django.db import models


class Viaje(models.Model):
    """
    Esta clase sirve para:
    1. Representar la tabla Viaje (N:1 con Usuario; 1:N con Destino, Actividad, Gasto y Nota).
    2. Guardar el nombre, las fechas, el presupuesto y el estado del viaje.
    3. Permitir el borrado lógico con el campo activo.
    """

    # Estados posibles del viaje, en el orden en que avanzan
    PLANEADO = "planeado"
    EN_CURSO = "en_curso"
    FINALIZADO = "finalizado"
    CANCELADO = "cancelado"

    # Lista de opciones que Django muestra y valida (valor guardado, texto legible)
    ESTADOS = [
        (PLANEADO, "Planeado"),
        (EN_CURSO, "En curso"),
        (FINALIZADO, "Finalizado"),
        (CANCELADO, "Cancelado"),
    ]

    # Estados en los que ya no se permite agregar actividades ni gastos
    ESTADOS_CERRADOS = (FINALIZADO, CANCELADO)

    # Clave primaria de la tabla
    id_viaje = models.AutoField(primary_key=True)
    # Dueño del viaje; la columna en la base se llama id_usuario
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="viajes",
        db_column="id_usuario",
    )
    # Nombre del viaje
    nombre = models.CharField(max_length=150)
    # Fecha en que empieza el viaje
    fecha_inicio = models.DateField()
    # Fecha en que termina el viaje
    fecha_fin = models.DateField()
    # Dinero disponible para el viaje (decimal para no perder precisión)
    presupuesto = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    # Estado actual del viaje
    estado = models.CharField(max_length=12, choices=ESTADOS, default=PLANEADO)
    # Marca de borrado lógico
    activo = models.BooleanField(default=True)

    class Meta:
        # Nombre de la tabla en PostgreSQL, igual al del diagrama relacional
        db_table = "viaje"

    def __str__(self):
        """
        Este método sirve para mostrar el viaje como texto en el panel de administración.
        """
        # Se muestra el nombre del viaje
        return self.nombre
