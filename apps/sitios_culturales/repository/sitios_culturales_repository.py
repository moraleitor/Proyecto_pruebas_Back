from typing import Optional
from django.db.models import QuerySet
from apps.sitios_culturales.models import SitioCultural


class SitiosCulturalesRepository:
    # Aquí estamos declarando una referencia a la clase del modelo
    model = SitioCultural

    def create(self, **data) -> SitioCultural:
        return SitioCultural.objects.create(**data)

    def update(self, id: int, **data) -> Optional[SitioCultural]:
        obj = SitioCultural.objects.filter(pk=id).first()
        if not obj:
            return None

        for field, value in data.items():
            setattr(obj, field, value)

        obj.save()
        return obj

    # Método recomendado para "eliminar": cambia el estado del registro a inactivo
    def deactivate(self, id: int) -> bool:
        updated = SitioCultural.objects.filter(pk=id).update(sitio_estado='0')
        return updated > 0

    def list_sitios_culturales(self) -> QuerySet[SitioCultural]:
        return self.model.objects.select_related('destino').all()

    def get_by_id(self, id: int) -> Optional[SitioCultural]:
        return SitioCultural.objects.select_related('destino').filter(pk=id).first()
