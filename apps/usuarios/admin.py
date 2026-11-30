from django.contrib import admin

from apps.usuarios.models import Usuario


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    """
    Esta clase sirve para consultar los usuarios desde el panel /admin/.
    La contraseña aparece solo de lectura porque está guardada como hash.
    """

    # Columnas que se ven en la lista de usuarios
    list_display = ("id_usuario", "usuario", "correo", "nombre", "activo")
    # Columnas que funcionan como enlace para abrir el detalle
    list_display_links = ("id_usuario", "usuario")
    # Campos por los que se puede buscar
    search_fields = ("usuario", "correo")
    # El hash de la contraseña y el último ingreso no se editan a mano
    readonly_fields = ("password", "last_login")
    # Se ocultan los campos de permisos avanzados para simplificar el formulario
    exclude = ("groups", "user_permissions")
