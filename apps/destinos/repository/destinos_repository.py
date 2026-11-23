from typing import Optional
from django.db.models import QuerySet
from apps.destinos.models import Destino


class DestinosRepository:
    # Aquí estamos declarando una referencia a la clase del modelo
    model = Destino

    def create(self, **data) -> Destino:
        return Destino.objects.create(**data)

    def update(self, id: int, **data) -> Optional[Destino]:
        obj = Destino.objects.filter(pk=id).first()
        if not obj:
            return None

        for field, value in data.items():
            setattr(obj, field, value)

        obj.save()
        return obj

    # Método recomendado para "eliminar": cambia el estado del registro a inactivo
    def deactivate(self, id: int) -> bool:
        updated = Destino.objects.filter(pk=id).update(destino_estado='0')
        return updated > 0

    def list_destinos(self) -> QuerySet[Destino]:
        return self.model.objects.all()

    def get_by_id(self, id: int) -> Optional[Destino]:
        return Destino.objects.filter(pk=id).first()

    def get_by_nombre(self, nombre: str) -> Optional[Destino]:
        return Destino.objects.filter(destino_nombre=nombre).first()
