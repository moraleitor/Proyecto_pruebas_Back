# Esta capa orquesta las reglas de negocio y es la que se comunica con la capa repository

from typing import Optional
from django.db.models import QuerySet
from apps.notas.models import Nota
from apps.notas.repository.notas_repository import NotasRepository


class NotasService:

    def __init__(self, repository: Optional[NotasRepository] = None) -> None:
        self.repository = repository or NotasRepository()

    # ------------- Consultas ------------------

    def list_notas(self) -> QuerySet[Nota]:
        return self.repository.list_notas()

    def get_nota_id(self, id: int) -> Optional[Nota]:
        return self.repository.get_by_id(id)

    # ------------ Create ------------------

    def create_nota(self, **data) -> Nota:

        # Estado por defecto: activo
        data.setdefault("nota_estado", "1")
        return self.repository.create(**data)

    # ------------ Update ------------------

    def update_nota(self, id: int, **data) -> Optional[Nota]:
        obj = self.repository.get_by_id(id)
        if not obj:
            return None  # No existe -> no se puede actualizar

        # Un registro inactivo no se puede actualizar
        if obj.nota_estado != "1":
            raise ValueError("El registro está inactivo, no se puede actualizar.")


        return self.repository.update(id, **data)

    # ------------ Delete (lógico) ------------------

    def deactivate_nota(self, id: int) -> bool:
        obj = self.repository.get_by_id(id)
        if not obj:
            return False
        return self.repository.deactivate(id)
