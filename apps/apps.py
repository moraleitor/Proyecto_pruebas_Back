from django.apps import AppConfig


class TravelmateConfig(AppConfig):
    """
    Esta clase sirve para registrar en Django la app general de TravelMate,
    que reúne los modelos, el panel de administración y las capas
    (api, service y repository) de todos los módulos.
    """

    # Campo que se usa como clave primaria por defecto
    default_auto_field = "django.db.models.AutoField"
    # Ruta de Python donde vive la app (la carpeta apps/)
    name = "apps"
    # Nombre corto con el que Django identifica la app (se usa en AUTH_USER_MODEL y las migraciones)
    label = "travelmate"
