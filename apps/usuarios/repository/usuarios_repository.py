from typing import Optional
from django.db.models import QuerySet
from apps.usuarios.models import Usuario


class UsuariosRepository:
    # Aquí estamos declarando una referencia a la clase del modelo
    model = Usuario

    def create(self, **data) -> Usuario:
        return Usuario.objects.create(**data)

    def update(self, id: int, **data) -> Optional[Usuario]:
        obj = Usuario.objects.filter(pk=id).first()
        if not obj:
            return None

        for field, value in data.items():
            setattr(obj, field, value)

        obj.save()
        return obj

    # Método recomendado para "eliminar": cambia el estado del registro a inactivo
    def deactivate(self, id: int) -> bool:
        updated = Usuario.objects.filter(pk=id).update(usuario_estado='0')
        return updated > 0

    def list_usuarios(self) -> QuerySet[Usuario]:
        return self.model.objects.all()

    def get_by_id(self, id: int) -> Optional[Usuario]:
        return Usuario.objects.filter(pk=id).first()

    def get_by_email(self, email: str) -> Optional[Usuario]:
        return Usuario.objects.filter(usuario_email=email).first()
