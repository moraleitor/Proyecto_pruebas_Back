from django.db import models


class Destino(models.Model):
    destino_id = models.AutoField(primary_key=True)
    destino_nombre = models.CharField(max_length=150, unique=True)
    destino_pais = models.CharField(max_length=100)
    destino_ciudad = models.CharField(max_length=100, blank=True, null=True)
    destino_descripcion = models.TextField(blank=True, null=True)
    destino_estado = models.CharField(max_length=1, default='1')

    # Este método es equivalente al toString
    def __str__(self):
        return f"{self.destino_nombre}"
