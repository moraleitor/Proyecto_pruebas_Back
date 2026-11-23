from django.db import models
from apps.usuarios.models import Usuario
from apps.destinos.models import Destino


class Viaje(models.Model):
    viaje_id = models.AutoField(primary_key=True)
    viaje_titulo = models.CharField(max_length=200)
    viaje_fecha_inicio = models.DateField()
    viaje_fecha_fin = models.DateField()
    viaje_presupuesto = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    viaje_estado = models.CharField(max_length=1, default='1')

    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name='viajes'
    )

    destino = models.ForeignKey(
        Destino,
        on_delete=models.CASCADE,
        related_name='viajes'
    )

    # Este método es equivalente al toString
    def __str__(self):
        return f"{self.viaje_titulo}"
