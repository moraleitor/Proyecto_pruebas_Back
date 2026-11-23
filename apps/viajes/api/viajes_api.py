from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.viajes.api.serializers.serializers_viajes import ViajesSerializer
from apps.viajes.service.viajes_service import ViajesService


class ViajeApi(APIView):

    permission_classes = [IsAuthenticated]

    service = ViajesService()

    def get_object(self, id: int):
        return self.service.get_viaje_id(id)

    def get(self, request, id: int = None):
        # Sin id -> lista completa
        if id is None:
            objetos = self.service.list_viajes()
            serializer = ViajesSerializer(objetos, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

        # Con id -> un solo registro
        obj = self.get_object(id)
        if not obj:
            return Response({"detail": "Viaje no encontrado."}, status=status.HTTP_404_NOT_FOUND)

        serializer = ViajesSerializer(obj)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = ViajesSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        try:
            obj = self.service.create_viaje(**serializer.validated_data)
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(ViajesSerializer(obj).data, status=status.HTTP_201_CREATED)

    def put(self, request, id: int):
        obj = self.get_object(id)
        if not obj:
            return Response({"detail": "Viaje no encontrado."}, status=status.HTTP_404_NOT_FOUND)

        serializer = ViajesSerializer(obj, data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        try:
            updated = self.service.update_viaje(id, **serializer.validated_data)
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        if not updated:
            return Response({"detail": "Viaje no encontrado."}, status=status.HTTP_404_NOT_FOUND)

        return Response(ViajesSerializer(updated).data, status=status.HTTP_200_OK)

    def delete(self, request, id: int):
        deleted = self.service.deactivate_viaje(id)
        if not deleted:
            return Response({"detail": "Viaje no encontrado."}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)
