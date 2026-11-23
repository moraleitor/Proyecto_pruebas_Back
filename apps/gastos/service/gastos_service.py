# Esta capa orquesta las reglas de negocio y es la que se comunica con la capa repository

from typing import Optional
from django.db.models import QuerySet
from apps.gastos.models import Gasto
from apps.gastos.repository.gastos_repository import GastosRepository


class GastosService:

    def __init__(self, repository: Optional[GastosRepository] = None) -> None:
        self.repository = repository or GastosRepository()

    # ------------- Consultas ------------------

    def list_gastos(self) -> QuerySet[Gasto]:
        return self.repository.list_gastos()

    def get_gasto_id(self, id: int) -> Optional[Gasto]:
        return self.repository.get_by_id(id)

    # ------------ Create ------------------

    def create_gasto(self, **data) -> Gasto:
        self._validar_reglas(data)

        # Estado por defecto: activo
        data.setdefault("gasto_estado", "1")
        return self.repository.create(**data)

    # ------------ Update ------------------

    def update_gasto(self, id: int, **data) -> Optional[Gasto]:
        obj = self.repository.get_by_id(id)
        if not obj:
            return None  # No existe -> no se puede actualizar

        # Un registro inactivo no se puede actualizar
        if obj.gasto_estado != "1":
            raise ValueError("El registro está inactivo, no se puede actualizar.")

        self._validar_reglas(data)

        return self.repository.update(id, **data)

    # ------------ Delete (lógico) ------------------

    def deactivate_gasto(self, id: int) -> bool:
        obj = self.repository.get_by_id(id)
        if not obj:
            return False
        return self.repository.deactivate(id)

    # ------------ Reglas de negocio ------------------

    def _validar_reglas(self, data: dict) -> None:
        if data.get("gasto_monto") is not None and data["gasto_monto"] <= 0:
            raise ValueError("El monto del gasto debe ser mayor a cero.")
