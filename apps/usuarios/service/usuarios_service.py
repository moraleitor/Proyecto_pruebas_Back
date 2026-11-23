# Esta capa orquesta las reglas de negocio y es la que se comunica con la capa repository

from typing import Optional
from django.db.models import QuerySet
from apps.usuarios.models import Usuario
from apps.usuarios.repository.usuarios_repository import UsuariosRepository


class UsuariosService:

    def __init__(self, repository: Optional[UsuariosRepository] = None) -> None:
        self.repository = repository or UsuariosRepository()

    # ------------- Consultas ------------------

    def list_usuarios(self) -> QuerySet[Usuario]:
        return self.repository.list_usuarios()

    def get_usuario_id(self, id: int) -> Optional[Usuario]:
        return self.repository.get_by_id(id)

    def get_usuario_email(self, email: str) -> Optional[Usuario]:
        return self.repository.get_by_email(email)

    # ------------ Create ------------------

    def create_usuario(self, **data) -> Usuario:
        # Validar email único a nivel de negocio
        email = data.get("usuario_email")
        if email and self.repository.get_by_email(email):
            raise ValueError("Ya existe un usuario registrado con ese correo electrónico.")


        # Estado por defecto: activo
        data.setdefault("usuario_estado", "1")
        return self.repository.create(**data)

    # ------------ Update ------------------

    def update_usuario(self, id: int, **data) -> Optional[Usuario]:
        obj = self.repository.get_by_id(id)
        if not obj:
            return None  # No existe -> no se puede actualizar

        # Un registro inactivo no se puede actualizar
        if obj.usuario_estado != "1":
            raise ValueError("El registro está inactivo, no se puede actualizar.")

        # Validar email único a nivel de negocio
        email = data.get("usuario_email")
        if email and email != obj.usuario_email:
            if self.repository.get_by_email(email):
                raise ValueError("Ya existe un usuario registrado con ese correo electrónico.")


        return self.repository.update(id, **data)

    # ------------ Delete (lógico) ------------------

    def deactivate_usuario(self, id: int) -> bool:
        obj = self.repository.get_by_id(id)
        if not obj:
            return False
        return self.repository.deactivate(id)
