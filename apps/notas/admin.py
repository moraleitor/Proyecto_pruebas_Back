from django.contrib import admin

from apps.notas.models import Nota


@admin.register(Nota)
class NotaAdmin(admin.ModelAdmin):
    list_display = ('nota_id', 'nota_titulo', 'nota_contenido', 'nota_estado')
    list_display_links = ('nota_id', 'nota_titulo')
    search_fields = ('nota_titulo',)
