from django.apps import AppConfig


class ViajesConfig(AppConfig):
    """
    Esta clase sirve para registrar la app de viajes en Django.
    """

    # Campo que se usa como clave primaria por defecto
    default_auto_field = "django.db.models.AutoField"
    # Ruta de Python donde vive la app
    name = "apps.viajes"
