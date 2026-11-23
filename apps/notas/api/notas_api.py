from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.notas.api.serializers.serializers_notas import NotasSerializer
from apps.notas.service.notas_service import NotasService


class NotaApi(APIView):

    permission_classes = [IsAuthenticated]

    service = NotasService()

    def get_object(self, id: int):
        return self.service.get_nota_id(id)

    def get(self, request, id: int = None):
        # Sin id -> lista completa
        if id is None:
            objetos = self.service.list_notas()
            serializer = NotasSerializer(objetos, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

        # Con id -> un solo registro
        obj = self.get_object(id)
        if not obj:
            return Response({"detail": "Nota no encontrado."}, status=status.HTTP_404_NOT_FOUND)

        serializer = NotasSerializer(obj)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = NotasSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        try:
            obj = self.service.create_nota(**serializer.validated_data)
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(NotasSerializer(obj).data, status=status.HTTP_201_CREATED)

    def put(self, request, id: int):
        obj = self.get_object(id)
        if not obj:
            return Response({"detail": "Nota no encontrado."}, status=status.HTTP_404_NOT_FOUND)

        serializer = NotasSerializer(obj, data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        try:
            updated = self.service.update_nota(id, **serializer.validated_data)
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        if not updated:
            return Response({"detail": "Nota no encontrado."}, status=status.HTTP_404_NOT_FOUND)

        return Response(NotasSerializer(updated).data, status=status.HTTP_200_OK)

    def delete(self, request, id: int):
        deleted = self.service.deactivate_nota(id)
        if not deleted:
            return Response({"detail": "Nota no encontrado."}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)
