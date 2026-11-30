"""
API base: la capa que recibe las peticiones HTTP.

Cada módulo expone el mismo CRUD (listar, consultar, crear, actualizar y
desactivar). Esta clase contiene ese comportamiento una sola vez y cada módulo
solo indica su serializer, su servicio y su nombre.
"""

from rest_framework import status  # códigos HTTP con nombre (200, 201, 404...)
from rest_framework.permissions import IsAuthenticated  # exige un token JWT válido
from rest_framework.response import Response  # respuesta que DRF convierte a JSON
from rest_framework.views import APIView  # clase base de las vistas de DRF


class CrudApi(APIView):
    """
    Esta clase sirve para:
    1. Exponer GET, POST, PUT, PATCH y DELETE de un módulo con el mismo patrón.
    2. Pedir autenticación JWT en todas las rutas.
    3. Traducir los errores de negocio (ValueError) en respuestas 400 claras.
    """

    # Solo pueden entrar usuarios con un token válido
    permission_classes = [IsAuthenticated]

    # Serializer que valida y da formato a los datos (lo define cada hijo)
    serializer_class = None

    # Servicio con las reglas de negocio del módulo (lo define cada hijo)
    service = None

    # Nombre que aparece en los mensajes de "no encontrado"
    nombre_recurso = "Registro"

    # Parámetros de la URL por los que se puede filtrar el listado (ej. ?viaje=3)
    filtros_permitidos = ()

    # ------------------------- Ayudas internas -------------------------

    def armar_respuesta(self, objeto):
        """
        Este método sirve para convertir un objeto en el diccionario que se
        devuelve al cliente. Los hijos lo pueden ampliar con datos extra.
        """
        # El serializer transforma el modelo en datos simples (JSON)
        return self.serializer_class(objeto).data

    def no_encontrado(self):
        """
        Este método sirve para responder 404 con un mensaje uniforme.
        """
        # Respuesta con el nombre del recurso para que el mensaje sea claro
        return Response(
            {"detail": f"{self.nombre_recurso} no encontrado."},
            status=status.HTTP_404_NOT_FOUND,
        )

    def leer_filtros(self, request):
        """
        Este método sirve para leer de la URL los filtros permitidos y
        convertirlos en números enteros. Lanza ValueError si alguno no lo es.
        """
        # Diccionario donde se acumulan los filtros encontrados
        filtros = {}
        # Se revisa cada filtro que este módulo admite
        for campo in self.filtros_permitidos:
            # Se toma el valor de la URL, o None si no vino
            valor = request.query_params.get(campo)
            # Solo se procesan los filtros que realmente llegaron
            if valor is not None:
                try:
                    # Los filtros son ids, así que deben ser enteros
                    filtros[campo] = int(valor)
                except ValueError:
                    raise ValueError(f"El filtro '{campo}' debe ser un número entero.")
        # Se devuelven los filtros ya convertidos
        return filtros

    # ------------------------- Operaciones HTTP -------------------------

    def get(self, request, id=None):
        """
        Este método sirve para consultar: sin id devuelve la lista y con id
        devuelve un solo registro.
        """
        # Sin id en la URL se trata de un listado
        if id is None:
            try:
                # Se leen los filtros de la URL (si los hay)
                filtros = self.leer_filtros(request)
            except ValueError as error:
                # Un filtro mal escrito es un error del cliente
                return Response({"detail": str(error)}, status=status.HTTP_400_BAD_REQUEST)
            # El servicio devuelve solo lo que pertenece al usuario autenticado
            objetos = self.service.listar(request.user, **filtros)
            # many=True indica que se serializa una lista de objetos
            datos = self.serializer_class(objetos, many=True).data
            return Response(datos, status=status.HTTP_200_OK)

        # Con id se busca un único registro del usuario
        objeto = self.service.obtener(request.user, id)
        # Si no existe (o es de otra persona) se responde 404
        if objeto is None:
            return self.no_encontrado()
        # Si existe, se devuelve su información
        return Response(self.armar_respuesta(objeto), status=status.HTTP_200_OK)

    def post(self, request):
        """
        Este método sirve para crear un registro nuevo con los datos enviados.
        """
        # El serializer valida el formato de los datos recibidos
        serializer = self.serializer_class(data=request.data)
        # Si algún dato no cumple, se informan todos los errores
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        try:
            # El servicio aplica las reglas de negocio y guarda el registro
            objeto = self.service.crear(request.user, **serializer.validated_data)
        except ValueError as error:
            # Una regla de negocio incumplida se informa como error 400
            return Response({"detail": str(error)}, status=status.HTTP_400_BAD_REQUEST)
        # 201 indica que el recurso fue creado
        return Response(self.armar_respuesta(objeto), status=status.HTTP_201_CREATED)

    def actualizar(self, request, id, parcial):
        """
        Este método sirve para PUT (actualización completa) y PATCH
        (actualización parcial); la única diferencia es el parámetro 'parcial'.
        """
        # Se busca el registro actual; si no es del usuario se responde 404
        existente = self.service.obtener(request.user, id)
        if existente is None:
            return self.no_encontrado()
        # El serializer valida los datos nuevos (parcial=True permite enviar solo algunos)
        serializer = self.serializer_class(existente, data=request.data, partial=parcial)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        try:
            # El servicio revisa las reglas y guarda los cambios
            actualizado = self.service.actualizar(request.user, id, **serializer.validated_data)
        except ValueError as error:
            return Response({"detail": str(error)}, status=status.HTTP_400_BAD_REQUEST)
        # Si el servicio devolvió None, el registro desapareció entre la consulta y el guardado
        if actualizado is None:
            return self.no_encontrado()
        # Se devuelve el registro con los cambios aplicados
        return Response(self.armar_respuesta(actualizado), status=status.HTTP_200_OK)

    def put(self, request, id):
        """
        Este método sirve para reemplazar los datos de un registro (todos los campos).
        """
        return self.actualizar(request, id, parcial=False)

    def patch(self, request, id):
        """
        Este método sirve para modificar solo algunos campos de un registro.
        """
        return self.actualizar(request, id, parcial=True)

    def delete(self, request, id):
        """
        Este método sirve para el borrado lógico: el registro queda inactivo
        y ya no aparece en las consultas.
        """
        # El servicio devuelve False si el registro no existe o no es del usuario
        if not self.service.desactivar(request.user, id):
            return self.no_encontrado()
        # 204 significa "hecho, sin contenido para devolver"
        return Response(status=status.HTTP_204_NO_CONTENT)
