"""
Base común de las pruebas de integración.

Las pruebas de integración recorren el sistema completo: petición HTTP,
serializer, servicio, repositorio y base de datos.
"""

from django.test import TestCase  # clase de pruebas con base de datos temporal
from rest_framework.test import APIClient  # cliente que simula peticiones HTTP a la API

from tests.fabricas import CONTRASENA, crear_usuario


class ApiTestCase(TestCase):
    """
    Esta clase sirve para:
    1. Dar a cada prueba un cliente HTTP listo para usar.
    2. Crear usuarios y entregar un cliente ya autenticado con su token JWT.
    """

    def setUp(self):
        """
        Este método sirve para crear un cliente sin autenticar antes de cada prueba.
        """
        # Cliente que no envía token (simula a alguien sin sesión)
        self.cliente = APIClient()

    def cliente_de(self, usuario="ana_01"):
        """
        Este método sirve para crear un usuario, iniciar sesión por la API y
        devolver un cliente que envía su token en todas las peticiones.
        """
        # Se crea el usuario directamente en la base de datos
        crear_usuario(usuario)
        # Se inicia sesión con el endpoint real de login
        respuesta = self.cliente.post(
            "/usuarios/login/", {"usuario": usuario, "password": CONTRASENA}, format="json"
        )
        # Se crea un cliente nuevo para no mezclar las credenciales entre usuarios
        autenticado = APIClient()
        # Se agrega el token JWT al encabezado Authorization de todas sus peticiones
        autenticado.credentials(HTTP_AUTHORIZATION=f"Bearer {respuesta.data['access']}")
        # Se devuelve el cliente listo
        return autenticado

    def crear_viaje_api(self, cliente, **extra):
        """
        Este método sirve para crear un viaje por la API y devolver sus datos.
        """
        # Datos mínimos de un viaje válido (se pueden reemplazar con extra)
        datos = {
            "nombre": "Viaje a Cartagena",
            "fecha_inicio": "2026-12-10",
            "fecha_fin": "2026-12-20",
            "presupuesto": "1000000.00",
        }
        datos.update(extra)
        # Se envía la petición de creación
        respuesta = cliente.post("/viajes/", datos, format="json")
        # Si la creación falla, la prueba debe avisarlo de inmediato
        assert respuesta.status_code == 201, respuesta.data
        return respuesta.data
