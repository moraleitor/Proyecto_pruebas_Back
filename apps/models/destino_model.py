"""
Modelo de la tabla Destino: los lugares que se visitan dentro de un viaje.
"""

from django.db import models

from apps.models.viaje_model import Viaje


class Destino(models.Model):
    """
    Esta clase sirve para:
    1. Representar la tabla Destino (N:1 con Viaje; 1:N con Sitio_cultural).
    2. Guardar el nombre del lugar y sus coordenadas (opcionales).
    3. Permitir el borrado lógico con el campo activo.
    """

    # Clave primaria de la tabla
    id_destino = models.AutoField(primary_key=True)
    # Viaje al que pertenece el destino; la columna se llama id_viaje
    viaje = models.ForeignKey(
        Viaje, on_delete=models.CASCADE, related_name="destinos", db_column="id_viaje"
    )
    # Nombre del lugar
    nombre = models.CharField(max_length=150)
    # Latitud en grados (entre -90 y 90); puede quedar vacía
    latitud = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    # Longitud en grados (entre -180 y 180); puede quedar vacía
    longitud = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    # Marca de borrado lógico
    activo = models.BooleanField(default=True)

    class Meta:
        # Nombre de la tabla en PostgreSQL, igual al del diagrama relacional
        db_table = "destino"

    def __str__(self):
        """
        Este método sirve para mostrar el destino como texto en el panel de administración.
        """
        # Se muestra el nombre del destino
        return self.nombre
