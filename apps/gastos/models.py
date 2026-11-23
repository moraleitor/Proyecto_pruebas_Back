from django.db import models
from apps.viajes.models import Viaje


class Gasto(models.Model):
    gasto_id = models.AutoField(primary_key=True)
    gasto_concepto = models.CharField(max_length=200)
    gasto_monto = models.DecimalField(max_digits=12, decimal_places=2)
    gasto_fecha = models.DateField()
    gasto_estado = models.CharField(max_length=1, default='1')

    viaje = models.ForeignKey(
        Viaje,
        on_delete=models.CASCADE,
        related_name='gastos'
    )

    # Este método es equivalente al toString
    def __str__(self):
        return f"{self.gasto_concepto}"
