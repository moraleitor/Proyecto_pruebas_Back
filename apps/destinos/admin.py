from django.contrib import admin

from apps.destinos.models import Destino


@admin.register(Destino)
class DestinoAdmin(admin.ModelAdmin):
    list_display = ('destino_id', 'destino_nombre', 'destino_pais', 'destino_ciudad', 'destino_descripcion', 'destino_estado')
    list_display_links = ('destino_id', 'destino_nombre')
    search_fields = ('destino_nombre', 'destino_pais',)
