# Esta capa orquesta las reglas de negocio y es la que se comunica con la capa repository

from typing import Optional
from django.db.models import QuerySet
from apps.viajes.models import Viaje
from apps.viajes.repository.viajes_repository import ViajesRepository


class ViajesService:

    def __init__(self, repository: Optional[ViajesRepository] = None) -> None:
        self.repository = repository or ViajesRepository()

    # ------------- Consultas ------------------

    def list_viajes(self) -> QuerySet[Viaje]:
        return self.repository.list_viajes()

    def get_viaje_id(self, id: int) -> Optional[Viaje]:
        return self.repository.get_by_id(id)

    # ------------ Create ------------------

    def create_viaje(self, **data) -> Viaje:
        self._validar_reglas(data)

        # Estado por defecto: activo
        data.setdefault("viaje_estado", "1")
        return self.repository.create(**data)

    # ------------ Update ------------------

    def update_viaje(self, id: int, **data) -> Optional[Viaje]:
        obj = self.repository.get_by_id(id)
        if not obj:
            return None  # No existe -> no se puede actualizar

        # Un registro inactivo no se puede actualizar
        if obj.viaje_estado != "1":
            raise ValueError("El registro está inactivo, no se puede actualizar.")

        self._validar_reglas(data)

        return self.repository.update(id, **data)

    # ------------ Delete (lógico) ------------------

    def deactivate_viaje(self, id: int) -> bool:
        obj = self.repository.get_by_id(id)
        if not obj:
            return False
        return self.repository.deactivate(id)

    # ------------ Reglas de negocio ------------------

    def _validar_reglas(self, data: dict) -> None:
        if data.get("viaje_fecha_inicio") and data.get("viaje_fecha_fin") and data["viaje_fecha_fin"] < data["viaje_fecha_inicio"]:
            raise ValueError("La fecha de fin no puede ser anterior a la fecha de inicio.")
        if data.get("viaje_presupuesto") is not None and data["viaje_presupuesto"] < 0:
            raise ValueError("El presupuesto no puede ser negativo.")
