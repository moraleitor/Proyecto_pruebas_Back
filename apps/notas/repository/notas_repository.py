from typing import Optional
from django.db.models import QuerySet
from apps.notas.models import Nota


class NotasRepository:
    # Aquí estamos declarando una referencia a la clase del modelo
    model = Nota

    def create(self, **data) -> Nota:
        return Nota.objects.create(**data)

    def update(self, id: int, **data) -> Optional[Nota]:
        obj = Nota.objects.filter(pk=id).first()
        if not obj:
            return None

        for field, value in data.items():
            setattr(obj, field, value)

        obj.save()
        return obj

    # Método recomendado para "eliminar": cambia el estado del registro a inactivo
    def deactivate(self, id: int) -> bool:
        updated = Nota.objects.filter(pk=id).update(nota_estado='0')
        return updated > 0

    def list_notas(self) -> QuerySet[Nota]:
        return self.model.objects.select_related('viaje').all()

    def get_by_id(self, id: int) -> Optional[Nota]:
        return Nota.objects.select_related('viaje').filter(pk=id).first()
