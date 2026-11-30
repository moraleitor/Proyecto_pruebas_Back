from django.apps import AppConfig


class DestinosConfig(AppConfig):
    """
    Esta clase sirve para registrar la app de destinos en Django.
    """

    # Campo que se usa como clave primaria por defecto
    default_auto_field = "django.db.models.AutoField"
    # Ruta de Python donde vive la app
    name = "apps.destinos"
