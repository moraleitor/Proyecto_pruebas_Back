"""
Modelo de la tabla Sitio_cultural: patrimonio, fiestas, gastronomía y
tradiciones asociados a un destino.
"""

from django.db import models

from apps.models.destino_model import Destino


class SitioCultural(models.Model):
    """
    Esta clase sirve para:
    1. Representar la tabla Sitio_cultural (N:1 con Destino).
    2. Guardar el nombre, el tipo y la descripción del sitio o tradición.
    3. Permitir el borrado lógico con el campo activo.
    """

    # Tipos de registro cultural permitidos
    PATRIMONIO = "patrimonio"
    FIESTA = "fiesta"
    GASTRONOMIA = "gastronomia"
    TRADICION = "tradicion"

    # Lista de opciones que Django muestra y valida (valor guardado, texto legible)
    TIPOS = [
        (PATRIMONIO, "Patrimonio"),
        (FIESTA, "Fiesta"),
        (GASTRONOMIA, "Gastronomía"),
        (TRADICION, "Tradición"),
    ]

    # Clave primaria de la tabla
    id_sitio = models.AutoField(primary_key=True)
    # Destino al que pertenece el registro; la columna se llama id_destino
    destino = models.ForeignKey(
        Destino, on_delete=models.CASCADE, related_name="sitios_culturales", db_column="id_destino"
    )
    # Nombre del sitio, fiesta, plato o tradición
    nombre = models.CharField(max_length=150)
    # Tipo de registro cultural
    tipo = models.CharField(max_length=12, choices=TIPOS)
    # Descripción del sitio o tradición
    descripcion = models.TextField(blank=True)
    # Marca de borrado lógico
    activo = models.BooleanField(default=True)

    class Meta:
        # Nombre de la tabla en PostgreSQL, igual al del diagrama relacional
        db_table = "sitio_cultural"

    def __str__(self):
        """
        Este método sirve para mostrar el sitio como texto en el panel de administración.
        """
        # Se muestra el nombre del sitio
        return self.nombre
