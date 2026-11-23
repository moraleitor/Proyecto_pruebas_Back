from django.db import models
from apps.viajes.models import Viaje


class Nota(models.Model):
    nota_id = models.AutoField(primary_key=True)
    nota_titulo = models.CharField(max_length=200)
    nota_contenido = models.TextField()
    nota_estado = models.CharField(max_length=1, default='1')

    viaje = models.ForeignKey(
        Viaje,
        on_delete=models.CASCADE,
        related_name='notas'
    )

    # Este método es equivalente al toString
    def __str__(self):
        return f"{self.nota_titulo}"
