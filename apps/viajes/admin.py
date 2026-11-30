from django.contrib import admin

from apps.viajes.models import Viaje


@admin.register(Viaje)
class ViajeAdmin(admin.ModelAdmin):
    """
    Esta clase sirve para consultar y editar viajes desde el panel /admin/.
    """

    # Columnas que se ven en la lista
    list_display = ("id_viaje", "nombre", "usuario", "fecha_inicio", "fecha_fin", "presupuesto", "estado", "activo")
    # Columnas que funcionan como enlace al detalle
    list_display_links = ("id_viaje", "nombre")
    # Campos por los que se puede buscar
    search_fields = ("nombre",)
    # Filtros laterales
    list_filter = ("estado", "activo")
