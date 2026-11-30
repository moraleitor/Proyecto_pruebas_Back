from django.contrib import admin

from apps.actividades.models import Actividad


@admin.register(Actividad)
class ActividadAdmin(admin.ModelAdmin):
    """
    Esta clase sirve para consultar y editar actividades desde el panel /admin/.
    """

    # Columnas que se ven en la lista
    list_display = ("id_actividad", "nombre", "viaje", "fecha", "hora", "activo")
    # Columnas que funcionan como enlace al detalle
    list_display_links = ("id_actividad", "nombre")
    # Campos por los que se puede buscar
    search_fields = ("nombre",)
