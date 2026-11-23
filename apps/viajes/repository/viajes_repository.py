from typing import Optional
from django.db.models import QuerySet
from apps.viajes.models import Viaje


class ViajesRepository:
    # Aquí estamos declarando una referencia a la clase del modelo
    model = Viaje

    def create(self, **data) -> Viaje:
        return Viaje.objects.create(**data)

    def update(self, id: int, **data) -> Optional[Viaje]:
        obj = Viaje.objects.filter(pk=id).first()
        if not obj:
            return None

        for field, value in data.items():
            setattr(obj, field, value)

        obj.save()
        return obj

    # Método recomendado para "eliminar": cambia el estado del registro a inactivo
    def deactivate(self, id: int) -> bool:
        updated = Viaje.objects.filter(pk=id).update(viaje_estado='0')
        return updated > 0

    def list_viajes(self) -> QuerySet[Viaje]:
        return self.model.objects.select_related('usuario', 'destino').all()

    def get_by_id(self, id: int) -> Optional[Viaje]:
        return Viaje.objects.select_related('usuario', 'destino').filter(pk=id).first()
