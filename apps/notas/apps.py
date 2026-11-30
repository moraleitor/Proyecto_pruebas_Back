from django.apps import AppConfig


class NotasConfig(AppConfig):
    """
    Esta clase sirve para registrar la app de notas y pendientes en Django.
    """

    # Campo que se usa como clave primaria por defecto
    default_auto_field = "django.db.models.AutoField"
    # Ruta de Python donde vive la app
    name = "apps.notas"
