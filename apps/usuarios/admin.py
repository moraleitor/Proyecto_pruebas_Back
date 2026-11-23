from django.contrib import admin

from apps.usuarios.models import Usuario


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ('usuario_id', 'usuario_nombre', 'usuario_email', 'usuario_telefono', 'usuario_estado')
    list_display_links = ('usuario_id', 'usuario_nombre')
    search_fields = ('usuario_nombre', 'usuario_email',)
