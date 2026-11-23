# Esta capa orquesta las reglas de negocio y es la que se comunica con la capa repository

from typing import Optional
from django.db.models import QuerySet
from apps.actividades.models import Actividad
from apps.actividades.repository.actividades_repository import ActividadesRepository


class ActividadesService:

    def __init__(self, repository: Optional[ActividadesRepository] = None) -> None:
        self.repository = repository or ActividadesRepository()

    # ------------- Consultas ------------------

    def list_actividades(self) -> QuerySet[Actividad]:
        return self.repository.list_actividades()

    def get_actividad_id(self, id: int) -> Optional[Actividad]:
        return self.repository.get_by_id(id)

    # ------------ Create ------------------

    def create_actividad(self, **data) -> Actividad:
        self._validar_reglas(data)

        # Estado por defecto: activo
        data.setdefault("actividad_estado", "1")
        return self.repository.create(**data)

    # ------------ Update ------------------

    def update_actividad(self, id: int, **data) -> Optional[Actividad]:
        obj = self.repository.get_by_id(id)
        if not obj:
            return None  # No existe -> no se puede actualizar

        # Un registro inactivo no se puede actualizar
        if obj.actividad_estado != "1":
            raise ValueError("El registro está inactivo, no se puede actualizar.")

        self._validar_reglas(data)

        return self.repository.update(id, **data)

    # ------------ Delete (lógico) ------------------

    def deactivate_actividad(self, id: int) -> bool:
        obj = self.repository.get_by_id(id)
        if not obj:
            return False
        return self.repository.deactivate(id)

    # ------------ Reglas de negocio ------------------

    def _validar_reglas(self, data: dict) -> None:
        if data.get("viaje") and data.get("actividad_fecha") and not (data["viaje"].viaje_fecha_inicio <= data["actividad_fecha"] <= data["viaje"].viaje_fecha_fin):
            raise ValueError("La fecha de la actividad debe estar dentro de las fechas del viaje.")
