from django.contrib import admin

from apps.gastos.models import Gasto


@admin.register(Gasto)
class GastoAdmin(admin.ModelAdmin):
    list_display = ('gasto_id', 'gasto_concepto', 'gasto_monto', 'gasto_fecha', 'gasto_estado')
    list_display_links = ('gasto_id', 'gasto_concepto')
    search_fields = ('gasto_concepto',)
