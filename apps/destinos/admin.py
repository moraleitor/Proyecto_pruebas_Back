from django.contrib import admin

from apps.destinos.models import Destino


@admin.register(Destino)
class DestinoAdmin(admin.ModelAdmin):
    """
    Esta clase sirve para consultar y editar destinos desde el panel /admin/.
    """

    # Columnas que se ven en la lista
    list_display = ("id_destino", "nombre", "viaje", "latitud", "longitud", "activo")
    # Columnas que funcionan como enlace al detalle
    list_display_links = ("id_destino", "nombre")
    # Campos por los que se puede buscar
    search_fields = ("nombre",)
