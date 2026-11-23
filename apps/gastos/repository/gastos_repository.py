from typing import Optional
from django.db.models import QuerySet
from apps.gastos.models import Gasto


class GastosRepository:
    # Aquí estamos declarando una referencia a la clase del modelo
    model = Gasto

    def create(self, **data) -> Gasto:
        return Gasto.objects.create(**data)

    def update(self, id: int, **data) -> Optional[Gasto]:
        obj = Gasto.objects.filter(pk=id).first()
        if not obj:
            return None

        for field, value in data.items():
            setattr(obj, field, value)

        obj.save()
        return obj

    # Método recomendado para "eliminar": cambia el estado del registro a inactivo
    def deactivate(self, id: int) -> bool:
        updated = Gasto.objects.filter(pk=id).update(gasto_estado='0')
        return updated > 0

    def list_gastos(self) -> QuerySet[Gasto]:
        return self.model.objects.select_related('viaje').all()

    def get_by_id(self, id: int) -> Optional[Gasto]:
        return Gasto.objects.select_related('viaje').filter(pk=id).first()
