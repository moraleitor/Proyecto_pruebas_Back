# Esta capa orquesta las reglas de negocio y es la que se comunica con la capa repository

from typing import Optional
from django.db.models import QuerySet
from apps.sitios_culturales.models import SitioCultural
from apps.sitios_culturales.repository.sitios_culturales_repository import SitiosCulturalesRepository


class SitiosCulturalesService:

    def __init__(self, repository: Optional[SitiosCulturalesRepository] = None) -> None:
        self.repository = repository or SitiosCulturalesRepository()

    # ------------- Consultas ------------------

    def list_sitios_culturales(self) -> QuerySet[SitioCultural]:
        return self.repository.list_sitios_culturales()

    def get_sitio_id(self, id: int) -> Optional[SitioCultural]:
        return self.repository.get_by_id(id)

    # ------------ Create ------------------

    def create_sitio(self, **data) -> SitioCultural:

        # Estado por defecto: activo
        data.setdefault("sitio_estado", "1")
        return self.repository.create(**data)

    # ------------ Update ------------------

    def update_sitio(self, id: int, **data) -> Optional[SitioCultural]:
        obj = self.repository.get_by_id(id)
        if not obj:
            return None  # No existe -> no se puede actualizar

        # Un registro inactivo no se puede actualizar
        if obj.sitio_estado != "1":
            raise ValueError("El registro está inactivo, no se puede actualizar.")


        return self.repository.update(id, **data)

    # ------------ Delete (lógico) ------------------

    def deactivate_sitio(self, id: int) -> bool:
        obj = self.repository.get_by_id(id)
        if not obj:
            return False
        return self.repository.deactivate(id)
