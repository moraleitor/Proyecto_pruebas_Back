"""
Paquete de modelos de TravelMate: un archivo por tabla.

Django solo reconoce los modelos que se importan aquí, por eso cada uno se
trae desde su archivo. Así el resto del proyecto puede escribir simplemente
"from apps.models import Viaje".
"""

# Usuario y su administrador (la tabla de la que cuelgan los viajes)
from apps.models.usuario_model import AdministradorUsuarios, Usuario  # noqa: F401
# Viaje (el centro del sistema)
from apps.models.viaje_model import Viaje  # noqa: F401
# Destino (pertenece a un viaje)
from apps.models.destino_model import Destino  # noqa: F401
# Actividad (pertenece a un viaje)
from apps.models.actividad_model import Actividad  # noqa: F401
# Gasto (pertenece a un viaje)
from apps.models.gasto_model import Gasto  # noqa: F401
# Sitio cultural (pertenece a un destino)
from apps.models.sitio_cultural_model import SitioCultural  # noqa: F401
# Nota o pendiente (pertenece a un viaje)
from apps.models.nota_model import Nota  # noqa: F401
