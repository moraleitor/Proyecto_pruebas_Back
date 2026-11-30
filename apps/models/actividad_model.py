"""
Modelo de la tabla Actividad: el itinerario de un viaje, con fecha y hora.
"""

from django.db import models

from apps.models.viaje_model import Viaje


class Actividad(models.Model):
    """
    Esta clase sirve para:
    1. Representar la tabla Actividad (N:1 con Viaje).
    2. Guardar el nombre, la descripción, la fecha y la hora de cada actividad.
    3. Permitir el borrado lógico con el campo activo.
    """

    # Clave primaria de la tabla
    id_actividad = models.AutoField(primary_key=True)
    # Viaje al que pertenece la actividad; la columna se llama id_viaje
    viaje = models.ForeignKey(
        Viaje, on_delete=models.CASCADE, related_name="actividades", db_column="id_viaje"
    )
    # Nombre de la actividad
    nombre = models.CharField(max_length=150)
    # Detalle opcional de la actividad
    descripcion = models.TextField(blank=True)
    # Día en que se hará la actividad
    fecha = models.DateField()
    # Hora a la que se hará la actividad
    hora = models.TimeField()
    # Marca de borrado lógico
    activo = models.BooleanField(default=True)

    class Meta:
        # Nombre de la tabla en PostgreSQL, igual al del diagrama relacional
        db_table = "actividad"

    def __str__(self):
        """
        Este método sirve para mostrar la actividad como texto en el panel de administración.
        """
        # Se muestra el nombre de la actividad
        return self.nombre
