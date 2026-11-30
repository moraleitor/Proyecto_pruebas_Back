from django.contrib import admin

from apps.notas.models import Nota


@admin.register(Nota)
class NotaAdmin(admin.ModelAdmin):
    """
    Esta clase sirve para consultar y editar notas desde el panel /admin/.
    """

    # Columnas que se ven en la lista
    list_display = ("id_nota", "viaje", "contenido", "es_pendiente", "completada", "activo")
    # Columnas que funcionan como enlace al detalle
    list_display_links = ("id_nota", "contenido")
    # Filtros laterales
    list_filter = ("es_pendiente", "completada")
