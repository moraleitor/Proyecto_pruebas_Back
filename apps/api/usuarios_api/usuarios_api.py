#usuarios_api.py: Solicitudes HTTP y respuestas.

"""
API de usuarios: registro, inicio de sesión (JWT) y perfil de la persona autenticada.
"""

from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.api.usuarios_api.serializers_usuarios import (
    LoginSerializer,
    PerfilSerializer,
    RegistroSerializer,
)
from apps.service.usuarios_service.usuarios_service import UsuariosService


class RegistroApi(APIView):
    """
    Esta clase sirve para:
    1. Permitir que una persona nueva se registre sin estar autenticada.
    2. Validar el formato de sus datos con el serializer.
    3. Delegar al servicio la regla de usuario y correo únicos.
    """

    # El registro es público: nadie tiene token todavía
    permission_classes = [AllowAny]
    # No se lee el token: si el navegador manda uno viejo, no debe bloquear el registro
    authentication_classes = []

    # Servicio compartido por todas las peticiones de esta vista
    service = UsuariosService()

    def post(self, request):
        """
        Este método sirve para crear la cuenta y devolver los datos públicos del usuario.
        """
        # Se valida el formato de los datos recibidos
        serializer = RegistroSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        try:
            # El servicio comprueba duplicados y crea la cuenta con la contraseña cifrada
            nuevo = self.service.registrar(**serializer.validated_data)
        except ValueError as error:
            return Response({"detail": str(error)}, status=status.HTTP_400_BAD_REQUEST)
        # Se responde con los datos del perfil (sin contraseña)
        return Response(PerfilSerializer(nuevo).data, status=status.HTTP_201_CREATED)


class LoginApi(TokenObtainPairView):
    """
    Esta clase sirve para iniciar sesión: recibe usuario y password y
    devuelve los tokens JWT (access y refresh) junto con los datos del usuario.
    """

    # La vista es pública porque aquí es donde se obtiene el token
    permission_classes = [AllowAny]
    # No se lee el token: un token viejo no debe impedir iniciar sesión
    authentication_classes = []
    # Serializer que valida las credenciales y arma la respuesta
    serializer_class = LoginSerializer


class PerfilApi(APIView):
    """
    Esta clase sirve para:
    1. Consultar el perfil de la persona autenticada.
    2. Actualizar su correo, nombre o celular.
    3. Dar de baja su cuenta con borrado lógico.
    """

    # Solo la persona autenticada puede ver o cambiar su perfil
    permission_classes = [IsAuthenticated]

    # Servicio compartido por todas las peticiones de esta vista
    service = UsuariosService()

    def get(self, request):
        """
        Este método sirve para devolver los datos del perfil.
        """
        # request.user es la persona que envió el token
        perfil = self.service.obtener_perfil(request.user)
        return Response(PerfilSerializer(perfil).data, status=status.HTTP_200_OK)

    def actualizar(self, request, parcial):
        """
        Este método sirve para PUT y PATCH: valida y guarda los cambios del perfil.
        """
        # El serializer valida los datos nuevos contra el usuario actual
        serializer = PerfilSerializer(request.user, data=request.data, partial=parcial)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        try:
            # El servicio revisa que el correo no sea de otra cuenta y guarda
            perfil = self.service.actualizar_perfil(request.user, **serializer.validated_data)
        except ValueError as error:
            return Response({"detail": str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(PerfilSerializer(perfil).data, status=status.HTTP_200_OK)

    def put(self, request):
        """
        Este método sirve para reemplazar los datos editables del perfil.
        """
        return self.actualizar(request, parcial=False)

    def patch(self, request):
        """
        Este método sirve para cambiar solo algunos datos del perfil.
        """
        return self.actualizar(request, parcial=True)

    def delete(self, request):
        """
        Este método sirve para desactivar la cuenta (borrado lógico).
        """
        # La cuenta queda inactiva y ya no puede iniciar sesión
        self.service.desactivar_cuenta(request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)
