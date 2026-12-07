#serializers_usuarios.py: Validación de los datos recibidos.

"""
Serializers de usuarios: validan el formato de los datos y definen qué se devuelve.
Aquí solo se revisa el formato (con expresiones regulares); las reglas de
negocio viven en el servicio.
"""

from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from apps.models import Usuario
from common.validadores import (
    validar_celular,
    validar_contrasena,
    validar_correo,
    validar_nombre_persona,
    validar_usuario,
)


class RegistroSerializer(serializers.Serializer):
    """
    Esta clase sirve para:
    1. Validar los datos del registro: usuario, correo y contraseña (nombre y celular opcionales).
    2. Aplicar las expresiones regulares a cada campo.
    3. No devolver nunca la contraseña (write_only).
    """

    # Nombre de usuario: 4 a 30 caracteres entre letras, números y guion bajo
    usuario = serializers.CharField(max_length=30, validators=[validar_usuario])
    # Correo con formato válido
    correo = serializers.EmailField(max_length=254, validators=[validar_correo])
    # Contraseña: solo se recibe, jamás se envía de vuelta
    password = serializers.CharField(write_only=True, max_length=64, validators=[validar_contrasena])
    # Nombre real, opcional
    nombre = serializers.CharField(
        max_length=100, required=False, allow_blank=True, validators=[validar_nombre_persona]
    )
    # Celular colombiano, opcional
    celular = serializers.CharField(
        max_length=13, required=False, allow_blank=True, validators=[validar_celular]
    )


class PerfilSerializer(serializers.ModelSerializer):
    """
    Esta clase sirve para:
    1. Mostrar los datos públicos del usuario (sin contraseña).
    2. Validar los cambios al perfil: correo, nombre y celular.
    3. Mantener el nombre de usuario como solo lectura.
    """

    # El correo se valida también con la expresión regular del proyecto
    correo = serializers.EmailField(max_length=254, validators=[validar_correo])
    # Nombre opcional con su patrón
    nombre = serializers.CharField(
        max_length=100, required=False, allow_blank=True, validators=[validar_nombre_persona]
    )
    # Celular opcional con su patrón
    celular = serializers.CharField(
        max_length=13, required=False, allow_blank=True, validators=[validar_celular]
    )

    class Meta:
        # Modelo que se serializa
        model = Usuario
        # Campos que se muestran
        fields = ["id_usuario", "usuario", "correo", "nombre", "celular"]
        # El id y el nombre de usuario no se pueden modificar desde el perfil
        read_only_fields = ["id_usuario", "usuario"]


class LoginSerializer(TokenObtainPairSerializer):
    """
    Esta clase sirve para:
    1. Validar usuario y contraseña con el mecanismo estándar de JWT.
    2. Entregar los tokens de acceso y de refresco.
    3. Incluir en la respuesta los datos básicos de la persona.
    """

    def validate(self, attrs):
        """
        Este método sirve para ejecutar el login normal y agregar los datos del usuario
        a la respuesta.
        """
        # super().validate comprueba las credenciales y genera los tokens
        datos = super().validate(attrs)
        # self.user es la persona que acaba de autenticarse
        datos["usuario"] = {
            "id_usuario": self.user.pk,
            "usuario": self.user.usuario,
            "correo": self.user.correo,
        }
        # Se devuelven los tokens junto con los datos del usuario
        return datos
