from typing import Optional
from django.db.models import QuerySet
from apps.actividades.models import Actividad


class ActividadesRepository:
    # Aquí estamos declarando una referencia a la clase del modelo
    model = Actividad

    def create(self, **data) -> Actividad:
        return Actividad.objects.create(**data)

    def update(self, id: int, **data) -> Optional[Actividad]:
        obj = Actividad.objects.filter(pk=id).first()
        if not obj:
            return None

        for field, value in data.items():
            setattr(obj, field, value)

        obj.save()
        return obj

    # Método recomendado para "eliminar": cambia el estado del registro a inactivo
    def deactivate(self, id: int) -> bool:
        updated = Actividad.objects.filter(pk=id).update(actividad_estado='0')
        return updated > 0

    def list_actividades(self) -> QuerySet[Actividad]:
        return self.model.objects.select_related('viaje').all()

    def get_by_id(self, id: int) -> Optional[Actividad]:
        return Actividad.objects.select_related('viaje').filter(pk=id).first()
