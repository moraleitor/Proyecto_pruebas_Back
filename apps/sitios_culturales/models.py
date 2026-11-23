from django.db import models
from apps.destinos.models import Destino


class SitioCultural(models.Model):
    sitio_id = models.AutoField(primary_key=True)
    sitio_nombre = models.CharField(max_length=200)
    sitio_tipo = models.CharField(max_length=100)
    sitio_direccion = models.CharField(max_length=255, blank=True, null=True)
    sitio_estado = models.CharField(max_length=1, default='1')

    destino = models.ForeignKey(
        Destino,
        on_delete=models.CASCADE,
        related_name='sitios_culturales'
    )

    # Este método es equivalente al toString
    def __str__(self):
        return f"{self.sitio_nombre}"
