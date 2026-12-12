#usuarios_service.py: Reglas de negocio del registro y actualización del perfil.

"""
Servicio de usuarios: reglas de negocio del registro y del perfil.
"""

from typing import Optional

from apps.models import Usuario
from apps.repository.usuarios_repository.usuarios_repository import UsuariosRepository


class UsuariosService:
    """
    Esta clase sirve para:
    1. Registrar usuarios nuevos comprobando que el usuario y el correo no estén repetidos.
    2. Consultar y actualizar el perfil de la persona que inició sesión.
    3. Desactivar la cuenta de forma lógica.
    """

    def __init__(self, repositorio: Optional[UsuariosRepository] = None) -> None:
        """
        Este método sirve para crear el servicio con su repositorio
        (se puede reemplazar en las pruebas).
        """
        # Se usa el repositorio recibido o uno nuevo
        self.repositorio = repositorio or UsuariosRepository()

    # ------------------------- Registro -------------------------

    def registrar(self, usuario: str, correo: str, password: str, **extra) -> Usuario:
        """
        Este método sirve para registrar una persona nueva.
        Lanza ValueError si el usuario o el correo ya están en uso.
        """
        # El nombre de usuario debe ser único en todo el sistema
        if self.repositorio.obtener_por_usuario(usuario):
            raise ValueError("Ya existe una cuenta con ese nombre de usuario.")
        # El correo también debe ser único
        if self.repositorio.obtener_por_correo(correo):
            raise ValueError("Ya existe una cuenta con ese correo electrónico.")
        # Se crea la cuenta; el repositorio guarda la contraseña como hash
        return self.repositorio.crear(usuario=usuario, correo=correo, password=password, **extra)

    # ------------------------- Perfil -------------------------

    def obtener_perfil(self, usuario: Usuario) -> Optional[Usuario]:
        """
        Este método sirve para consultar los datos actuales del perfil.
        """
        # Se vuelve a leer el usuario desde la base para devolver datos frescos
        return self.repositorio.obtener_por_id(usuario.pk)

    def actualizar_perfil(self, usuario: Usuario, **datos) -> Optional[Usuario]:
        """
        Este método sirve para modificar el correo, el nombre o el celular.
        Lanza ValueError si el nuevo correo ya pertenece a otra cuenta.
        """
        # Solo se revisa el correo cuando la persona lo está cambiando
        nuevo_correo = datos.get("correo")
        if nuevo_correo and nuevo_correo.lower() != usuario.correo.lower():
            # Si el correo ya lo tiene otra cuenta, se rechaza el cambio
            if self.repositorio.obtener_por_correo(nuevo_correo):
                raise ValueError("Ya existe una cuenta con ese correo electrónico.")
        # El repositorio guarda los cambios
        return self.repositorio.actualizar(usuario.pk, **datos)

    def desactivar_cuenta(self, usuario: Usuario) -> bool:
        """
        Este método sirve para dar de baja la cuenta (borrado lógico).
        Después de esto la persona ya no puede iniciar sesión.
        """
        # Se marca la cuenta como inactiva
        return self.repositorio.desactivar(usuario.pk)
