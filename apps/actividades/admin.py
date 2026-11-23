from django.contrib import admin

from apps.actividades.models import Actividad


@admin.register(Actividad)
class ActividadAdmin(admin.ModelAdmin):
    list_display = ('actividad_id', 'actividad_nombre', 'actividad_descripcion', 'actividad_fecha', 'actividad_estado')
    list_display_links = ('actividad_id', 'actividad_nombre')
    search_fields = ('actividad_nombre',)
