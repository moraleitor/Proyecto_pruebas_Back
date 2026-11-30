from django.contrib import admin

from apps.sitios_culturales.models import SitioCultural


@admin.register(SitioCultural)
class SitioCulturalAdmin(admin.ModelAdmin):
    """
    Esta clase sirve para consultar y editar sitios culturales desde el panel /admin/.
    """

    # Columnas que se ven en la lista
    list_display = ("id_sitio", "nombre", "tipo", "destino", "activo")
    # Columnas que funcionan como enlace al detalle
    list_display_links = ("id_sitio", "nombre")
    # Campos por los que se puede buscar
    search_fields = ("nombre",)
    # Filtro lateral por tipo
    list_filter = ("tipo",)
