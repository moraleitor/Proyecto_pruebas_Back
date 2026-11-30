"""
Pruebas unitarias del servicio de actividades (fechas y estado del viaje).
"""

from datetime import date, time

from django.test import TestCase

from apps.service.actividades_service.actividades_service import ActividadesService
from apps.models import Viaje
from tests.fabricas import crear_usuario, crear_viaje


class ActividadesServiceTests(TestCase):
    """
    Esta clase sirve para probar las reglas de negocio del itinerario.
    """

    def setUp(self):
        """
        Este método sirve para preparar un usuario y el servicio antes de cada prueba.
        """
        # Usuario dueño de los viajes de la prueba
        self.usuario = crear_usuario()
        # Servicio de actividades con su repositorio real
        self.servicio = ActividadesService()

    def test_rechaza_fecha_fuera_del_viaje(self):
        """
        Este método sirve para comprobar que la actividad deba estar dentro
        de las fechas del viaje (10 al 20 de diciembre de 2026).
        """
        # Se crea un viaje del 10 al 20 de diciembre
        viaje = crear_viaje(self.usuario)
        # Una fecha dentro del periodo sí se acepta
        dentro = self.servicio.crear(
            self.usuario, viaje=viaje, nombre="Tour guiado", fecha=date(2026, 12, 12), hora=time(9, 0)
        )
        self.assertEqual(dentro.fecha, date(2026, 12, 12))
        # Una fecha posterior al fin del viaje se rechaza
        with self.assertRaises(ValueError):
            self.servicio.crear(
                self.usuario, viaje=viaje, nombre="Muy tarde", fecha=date(2027, 1, 5), hora=time(9, 0)
            )

    def test_rechaza_actividad_en_viaje_cancelado(self):
        """
        Este método sirve para comprobar que no se creen actividades en
        viajes finalizados o cancelados.
        """
        # Se crea un viaje que ya está cancelado
        viaje = crear_viaje(self.usuario, estado=Viaje.CANCELADO)
        # Crear una actividad en él debe fallar, aunque la fecha sea válida
        with self.assertRaises(ValueError):
            self.servicio.crear(
                self.usuario, viaje=viaje, nombre="Tour guiado", fecha=date(2026, 12, 12), hora=time(9, 0)
            )
