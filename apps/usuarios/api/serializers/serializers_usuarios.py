# Hace las validaciones y limpieza de datos (no reglas de negocio)

from rest_framework import serializers
from apps.usuarios.models import Usuario


class UsuariosSerializer(serializers.ModelSerializer):

    class Meta:
        model = Usuario
        fields = [
            "usuario_id",
            "usuario_nombre",
            "usuario_email",
            "usuario_telefono",
            "usuario_estado",
        ]
