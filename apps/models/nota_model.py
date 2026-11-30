"""
Modelo de la tabla Nota: notas y pendientes (recordatorios) de un viaje.
"""

from django.db import models

from apps.models.viaje_model import Viaje


class Nota(models.Model):
    """
    Esta clase sirve para:
    1. Representar la tabla Nota (N:1 con Viaje).
    2. Guardar el contenido y, si es un pendiente, si ya se completó.
    3. Permitir el borrado lógico con el campo activo.
    """

    # Clave primaria de la tabla
    id_nota = models.AutoField(primary_key=True)
    # Viaje al que pertenece la nota; la columna se llama id_viaje
    viaje = models.ForeignKey(
        Viaje, on_delete=models.CASCADE, related_name="notas", db_column="id_viaje"
    )
    # Texto de la nota o del pendiente
    contenido = models.TextField()
    # True si la nota es un pendiente (una tarea por hacer)
    es_pendiente = models.BooleanField(default=False)
    # True si el pendiente ya se realizó
    completada = models.BooleanField(default=False)
    # Marca de borrado lógico
    activo = models.BooleanField(default=True)

    class Meta:
        # Nombre de la tabla en PostgreSQL, igual al del diagrama relacional
        db_table = "nota"

    def __str__(self):
        """
        Este método sirve para mostrar la nota como texto en el panel de administración.
        """
        # Se muestran los primeros 40 caracteres del contenido
        return self.contenido[:40]
