"""
API de gastos: CRUD, aprobación de gastos pendientes y resumen del presupuesto.
"""

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from common.api_base import CrudApi
from apps.api.gastos_api.serializers_gastos import (
    DecisionSerializer,
    GastosSerializer,
    ResumenPresupuestoSerializer,
)
from apps.service.gastos_service.gastos_service import GastosService


class GastosApi(CrudApi):
    """
    Esta clase sirve para exponer el CRUD de gastos.
    Admite filtrar la lista por viaje: /gastos/?viaje=3
    Al crear o consultar un gasto también informa si el viaje está en alerta de presupuesto.
    """

    # Serializer que valida los datos del gastos
    serializer_class = GastosSerializer
    # Servicio con las reglas de negocio de los gastos
    service = GastosService()
    # Nombre usado en los mensajes de "no encontrado"
    nombre_recurso = "Gasto"
    # Filtro permitido en el listado
    filtros_permitidos = ("viaje",)

    def armar_respuesta(self, objeto):
        """
        Este método sirve para agregar a la respuesta del gasto el aviso de alerta
        del presupuesto (True cuando se usó el 80 % o más).
        """
        # Se parte de los datos normales del gasto
        datos = dict(super().armar_respuesta(objeto))
        # Se calcula el resumen del viaje al que pertenece el gasto
        resumen = self.service.resumen_presupuesto(self.request.user, objeto.viaje_id)
        # Se agrega el aviso de alerta a la respuesta
        datos["alerta_presupuesto"] = bool(resumen and resumen["alerta"])
        return datos


class GastoDecisionApi(APIView):
    """
    Esta clase sirve para que el dueño del viaje acepte o rechace un gasto pendiente.
    """

    # Solo usuarios autenticados
    permission_classes = [IsAuthenticated]

    # Servicio con la regla de aprobación
    service = GastosService()

    def post(self, request, id):
        """
        Este método sirve para registrar la decisión: {"decision": "aprobado"} o {"decision": "rechazado"}.
        """
        # Se valida que la decisión sea una de las dos permitidas
        serializer = DecisionSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        try:
            # El servicio comprueba que sea el dueño y que el gasto esté pendiente
            gasto = self.service.decidir(request.user, id, serializer.validated_data["decision"])
        except ValueError as error:
            return Response({"detail": str(error)}, status=status.HTTP_400_BAD_REQUEST)
        # Si no apareció el gasto (o no es del usuario) se responde 404
        if gasto is None:
            return Response({"detail": "Gasto no encontrado."}, status=status.HTTP_404_NOT_FOUND)
        # Se devuelve el gasto con su nuevo estado
        return Response(GastosSerializer(gasto).data, status=status.HTTP_200_OK)


class ResumenPresupuestoApi(APIView):
    """
    Esta clase sirve para consultar el estado del presupuesto de un viaje.
    """

    # Solo usuarios autenticados
    permission_classes = [IsAuthenticated]

    # Servicio que calcula el resumen de viajes
    service = GastosService()

    def get(self, request, id_viaje):
        """
        Este método sirve para devolver total ejecutado, porcentaje, alerta,
        totales por categoría y gasto promedio diario.
        """
        # El servicio devuelve None si el viaje no existe o no es del usuario
        resumen = self.service.resumen_presupuesto(request.user, id_viaje)
        if resumen is None:
            return Response({"detail": "Viaje no encontrado."}, status=status.HTTP_404_NOT_FOUND)
        # Se da formato al resumen y se responde
        return Response(ResumenPresupuestoSerializer(resumen).data, status=status.HTTP_200_OK)
