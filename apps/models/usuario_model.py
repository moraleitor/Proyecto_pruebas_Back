#usuario_model.py: Contine Campos, tipos de datos y restricciones de unicidad.

"""
Modelo de la tabla Usuario.

TravelMate usa este modelo como usuario de Django: con él se registran las
personas, inician sesión (JWT) y se identifica a quién pertenece cada viaje.
"""


from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class AdministradorUsuarios(BaseUserManager):
    """
    Esta clase sirve para:
    1. Crear usuarios normales guardando la contraseña con hash.
    2. Crear superusuarios para entrar al panel de administración.
    3. Que Django sepa cómo construir un Usuario desde la consola.
    """

    def create_user(self, usuario, correo, password, **extra):
        """
        Este método sirve para crear un usuario normal.
        La contraseña nunca se guarda en texto plano: set_password la convierte en hash.
        """
        # Sin nombre de usuario no se puede identificar a la persona
        if not usuario:
            raise ValueError("El nombre de usuario es obligatorio.")
        # Sin correo no se puede contactar ni validar a la persona
        if not correo:
            raise ValueError("El correo es obligatorio.")
        # normalize_email pone el dominio del correo en minúsculas
        correo = self.normalize_email(correo)
        # Se construye el objeto Usuario con los datos recibidos
        nuevo = self.model(usuario=usuario, correo=correo, **extra)
        # Se guarda el hash de la contraseña (nunca el texto original)
        nuevo.set_password(password)
        # Se inserta el usuario en la base de datos
        nuevo.save(using=self._db)
        # Se devuelve el usuario creado
        return nuevo

    def create_superuser(self, usuario, correo, password, **extra):
        """
        Este método sirve para crear un administrador con acceso al panel /admin/.
        """
        # El superusuario necesita permisos de personal y de administrador
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        # Se reutiliza la creación normal con esos permisos extra
        return self.create_user(usuario, correo, password, **extra)


class Usuario(AbstractBaseUser, PermissionsMixin):
    """
    Esta clase sirve para:
    1. Representar la tabla Usuario del modelo relacional (1:N con Viaje).
    2. Guardar la contraseña como hash mediante el mecanismo de Django.
    3. Permitir el borrado lógico con el campo activo (un usuario inactivo no inicia sesión).
    """

    # Clave primaria de la tabla
    id_usuario = models.AutoField(primary_key=True)
    # Nombre con el que la persona inicia sesión; no se puede repetir
    usuario = models.CharField(max_length=30, unique=True)
    # Correo electrónico; no se puede repetir
    correo = models.EmailField(unique=True)
    # Nombre real de la persona (opcional)
    nombre = models.CharField(max_length=100, blank=True)
    # Número de celular (opcional)
    celular = models.CharField(max_length=13, blank=True)
    # Marca de borrado lógico: False significa que la cuenta fue desactivada
    activo = models.BooleanField(default=True)
    # Permite entrar al panel de administración de Django
    is_staff = models.BooleanField(default=False)

    # Campo que se usa como "usuario" al iniciar sesión
    USERNAME_FIELD = "usuario"
    # Campos que pide la consola al crear un superusuario (además del usuario y la contraseña)
    REQUIRED_FIELDS = ["correo"]

    # Administrador que sabe crear usuarios con la contraseña cifrada
    objects = AdministradorUsuarios()

    class Meta:
        # Nombre de la tabla en PostgreSQL, igual al del diagrama relacional
        db_table = "usuario"

    @property
    def is_active(self):
        """
        Este método sirve para que Django y el JWT consideren inactiva
        una cuenta desactivada (activo=False) y rechacen su inicio de sesión.
        """
        # Se devuelve el valor del campo activo
        return self.activo

    def __str__(self):
        """
        Este método sirve para mostrar el usuario como texto en el panel de administración.
        """
        # Se muestra el nombre de usuario
        return self.usuario
