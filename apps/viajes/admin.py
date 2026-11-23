from django.contrib import admin

from apps.viajes.models import Viaje


@admin.register(Viaje)
class ViajeAdmin(admin.ModelAdmin):
    list_display = ('viaje_id', 'viaje_titulo', 'viaje_fecha_inicio', 'viaje_fecha_fin', 'viaje_presupuesto', 'viaje_estado')
    list_display_links = ('viaje_id', 'viaje_titulo')
    search_fields = ('viaje_titulo',)
