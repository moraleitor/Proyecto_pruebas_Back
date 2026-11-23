from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.usuarios.api.serializers.serializers_usuarios import UsuariosSerializer
from apps.usuarios.service.usuarios_service import UsuariosService


class UsuarioApi(APIView):

    permission_classes = [IsAuthenticated]

    service = UsuariosService()

    def get_object(self, id: int):
        return self.service.get_usuario_id(id)

    def get(self, request, id: int = None):
        # Sin id -> lista completa
        if id is None:
            objetos = self.service.list_usuarios()
            serializer = UsuariosSerializer(objetos, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

        # Con id -> un solo registro
        obj = self.get_object(id)
        if not obj:
            return Response({"detail": "Usuario no encontrado."}, status=status.HTTP_404_NOT_FOUND)

        serializer = UsuariosSerializer(obj)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = UsuariosSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        try:
            obj = self.service.create_usuario(**serializer.validated_data)
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(UsuariosSerializer(obj).data, status=status.HTTP_201_CREATED)

    def put(self, request, id: int):
        obj = self.get_object(id)
        if not obj:
            return Response({"detail": "Usuario no encontrado."}, status=status.HTTP_404_NOT_FOUND)

        serializer = UsuariosSerializer(obj, data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        try:
            updated = self.service.update_usuario(id, **serializer.validated_data)
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        if not updated:
            return Response({"detail": "Usuario no encontrado."}, status=status.HTTP_404_NOT_FOUND)

        return Response(UsuariosSerializer(updated).data, status=status.HTTP_200_OK)

    def delete(self, request, id: int):
        deleted = self.service.deactivate_usuario(id)
        if not deleted:
            return Response({"detail": "Usuario no encontrado."}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)
