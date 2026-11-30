from django.contrib import admin

from apps.gastos.models import Gasto


@admin.register(Gasto)
class GastoAdmin(admin.ModelAdmin):
    """
    Esta clase sirve para consultar y editar gastos desde el panel /admin/.
    """

    # Columnas que se ven en la lista
    list_display = ("id_gasto", "descripcion", "categoria", "monto", "fecha", "estado_aprobacion", "activo")
    # Columnas que funcionan como enlace al detalle
    list_display_links = ("id_gasto", "descripcion")
    # Campos por los que se puede buscar
    search_fields = ("descripcion", "categoria")
    # Filtro lateral por estado de aprobación
    list_filter = ("estado_aprobacion",)
