"""
Paquete del panel de administración (/admin/): un archivo por módulo.

Django busca este paquete automáticamente; al importar cada archivo se
registran sus modelos en el panel.
"""

# Cada importación ejecuta el @admin.register de su archivo
from apps.admin import usuarios_admin  # noqa: F401
from apps.admin import viajes_admin  # noqa: F401
from apps.admin import destinos_admin  # noqa: F401
from apps.admin import actividades_admin  # noqa: F401
from apps.admin import gastos_admin  # noqa: F401
from apps.admin import sitios_culturales_admin  # noqa: F401
from apps.admin import notas_admin  # noqa: F401
