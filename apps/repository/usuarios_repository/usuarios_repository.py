#usuarios_repository.py: Consultas y almacenamiento de usuarios.

"""
Repositorio de usuarios: único lugar que consulta y guarda en la tabla Usuario.
"""

from typing import Optional  # indica que un método puede devolver un valor o None

from apps.models import Usuario


class UsuariosRepository:
    """
    Esta clase sirve para:
    1. Crear usuarios con la contraseña ya convertida en hash.
    2. Buscar usuarios por id, por nombre de usuario o por correo.
    3. Actualizar los datos del perfil y desactivar cuentas.
    """

    def crear(self, usuario: str, correo: str, password: str, **extra) -> Usuario:
        """
        Este método sirve para insertar un usuario nuevo.
        Usa el administrador del modelo, que cifra la contraseña.
        """
        # create_user guarda el hash de la contraseña, no el texto original
        return Usuario.objects.create_user(usuario=usuario, correo=correo, password=password, **extra)

    def obtener_por_id(self, id: int) -> Optional[Usuario]:
        """
        Este método sirve para buscar un usuario activo por su id.
        """
        # Solo se consideran cuentas activas
        return Usuario.objects.filter(pk=id, activo=True).first()

    def obtener_por_usuario(self, usuario: str) -> Optional[Usuario]:
        """
        Este método sirve para saber si ya existe un nombre de usuario
        (sin importar mayúsculas o minúsculas).
        """
        # iexact compara ignorando mayúsculas
        return Usuario.objects.filter(usuario__iexact=usuario).first()

    def obtener_por_correo(self, correo: str) -> Optional[Usuario]:
        """
        Este método sirve para saber si ya existe un correo registrado
        (sin importar mayúsculas o minúsculas).
        """
        # iexact compara ignorando mayúsculas
        return Usuario.objects.filter(correo__iexact=correo).first()

    def actualizar(self, id: int, **datos) -> Optional[Usuario]:
        """
        Este método sirve para modificar los datos del perfil de un usuario.
        """
        # Se busca la cuenta activa que se va a modificar
        usuario = self.obtener_por_id(id)
        # Si no existe, no hay nada que actualizar
        if usuario is None:
            return None
        # Se copia cada dato recibido al objeto
        for campo, valor in datos.items():
            setattr(usuario, campo, valor)
        # Se guardan los cambios
        usuario.save()
        # Se devuelve el usuario actualizado
        return usuario

    def desactivar(self, id: int) -> bool:
        """
        Este método sirve para el borrado lógico de la cuenta (activo=False).
        """
        # update() devuelve la cantidad de filas modificadas
        filas = Usuario.objects.filter(pk=id).update(activo=False)
        # True si la cuenta existía y se desactivó
        return filas > 0
