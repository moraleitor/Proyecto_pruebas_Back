from django.db import models


class Usuario(models.Model):
    usuario_id = models.AutoField(primary_key=True)
    usuario_nombre = models.CharField(max_length=200)
    usuario_email = models.EmailField(unique=True)
    usuario_telefono = models.CharField(max_length=15, blank=True, null=True)
    usuario_estado = models.CharField(max_length=1, default='1')

    # Este método es equivalente al toString
    def __str__(self):
        return f"{self.usuario_nombre}"
