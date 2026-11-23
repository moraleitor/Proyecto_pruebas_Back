from django.contrib import admin

from apps.sitios_culturales.models import SitioCultural


@admin.register(SitioCultural)
class SitioCulturalAdmin(admin.ModelAdmin):
    list_display = ('sitio_id', 'sitio_nombre', 'sitio_tipo', 'sitio_direccion', 'sitio_estado')
    list_display_links = ('sitio_id', 'sitio_nombre')
    search_fields = ('sitio_nombre', 'sitio_tipo',)
