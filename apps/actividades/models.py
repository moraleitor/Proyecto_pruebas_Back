from django.db import models
from apps.viajes.models import Viaje


class Actividad(models.Model):
    actividad_id = models.AutoField(primary_key=True)
    actividad_nombre = models.CharField(max_length=200)
    actividad_descripcion = models.TextField(blank=True, null=True)
    actividad_fecha = models.DateField()
    actividad_estado = models.CharField(max_length=1, default='1')

    viaje = models.ForeignKey(
        Viaje,
        on_delete=models.CASCADE,
        related_name='actividades'
    )

    # Este método es equivalente al toString
    def __str__(self):
        return f"{self.actividad_nombre}"
