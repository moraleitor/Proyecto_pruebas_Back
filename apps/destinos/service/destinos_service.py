# Esta capa orquesta las reglas de negocio y es la que se comunica con la capa repository

from typing import Optional
from django.db.models import QuerySet
from apps.destinos.models import Destino
from apps.destinos.repository.destinos_repository import DestinosRepository


class DestinosService:

    def __init__(self, repository: Optional[DestinosRepository] = None) -> None:
        self.repository = repository or DestinosRepository()

    # ------------- Consultas ------------------

    def list_destinos(self) -> QuerySet[Destino]:
        return self.repository.list_destinos()

    def get_destino_id(self, id: int) -> Optional[Destino]:
        return self.repository.get_by_id(id)

    def get_destino_nombre(self, nombre: str) -> Optional[Destino]:
        return self.repository.get_by_nombre(nombre)

    # ------------ Create ------------------

    def create_destino(self, **data) -> Destino:
        # Validar nombre único a nivel de negocio
        nombre = data.get("destino_nombre")
        if nombre and self.repository.get_by_nombre(nombre):
            raise ValueError("Ya existe un destino registrado con ese nombre.")


        # Estado por defecto: activo
        data.setdefault("destino_estado", "1")
        return self.repository.create(**data)

    # ------------ Update ------------------

    def update_destino(self, id: int, **data) -> Optional[Destino]:
        obj = self.repository.get_by_id(id)
        if not obj:
            return None  # No existe -> no se puede actualizar

        # Un registro inactivo no se puede actualizar
        if obj.destino_estado != "1":
            raise ValueError("El registro está inactivo, no se puede actualizar.")

        # Validar nombre único a nivel de negocio
        nombre = data.get("destino_nombre")
        if nombre and nombre != obj.destino_nombre:
            if self.repository.get_by_nombre(nombre):
                raise ValueError("Ya existe un destino registrado con ese nombre.")


        return self.repository.update(id, **data)

    # ------------ Delete (lógico) ------------------

    def deactivate_destino(self, id: int) -> bool:
        obj = self.repository.get_by_id(id)
        if not obj:
            return False
        return self.repository.deactivate(id)
