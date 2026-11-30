"""
Pruebas unitarias del servicio de viajes (fechas, estados y borrado lógico).
"""

from datetime import date, time  # fechas y horas de ejemplo

from django.test import TestCase

from apps.service.actividades_service.actividades_service import ActividadesService
from apps.models import Viaje
from apps.service.viajes_service.viajes_service import ViajesService
from tests.fabricas import crear_usuario, crear_viaje


class ViajesServiceTests(TestCase):
    """
    Esta clase sirve para probar las reglas de negocio de los viajes.
    """

    def setUp(self):
        """
        Este método sirve para preparar un usuario y el servicio antes de cada prueba.
        """
        # Usuario dueño de los viajes de la prueba
        self.usuario = crear_usuario()
        # Servicio de viajes con su repositorio real
        self.servicio = ViajesService()

    def test_crear_rechaza_fecha_final_anterior(self):
        """
        Este método sirve para comprobar que la fecha final no pueda ser
        anterior a la fecha inicial.
        """
        # Se intenta crear un viaje que termina antes de empezar
        with self.assertRaises(ValueError):
            self.servicio.crear(
                self.usuario,
                nombre="Viaje inválido",
                fecha_inicio=date(2026, 12, 20),
                fecha_fin=date(2026, 12, 10),
            )

    def test_estado_solo_avanza_por_transiciones_permitidas(self):
        """
        Este método sirve para comprobar el flujo de estados: planeado, en curso
        y finalizado; y que un viaje finalizado no pueda volver atrás.
        """
        # Se crea un viaje que empieza en estado planeado
        viaje = crear_viaje(self.usuario)
        # De planeado se puede pasar a en curso
        en_curso = self.servicio.actualizar(self.usuario, viaje.pk, estado=Viaje.EN_CURSO)
        self.assertEqual(en_curso.estado, Viaje.EN_CURSO)
        # De en curso se puede pasar a finalizado
        final = self.servicio.actualizar(self.usuario, viaje.pk, estado=Viaje.FINALIZADO)
        self.assertEqual(final.estado, Viaje.FINALIZADO)
        # De finalizado no se puede volver a planeado
        with self.assertRaises(ValueError):
            self.servicio.actualizar(self.usuario, viaje.pk, estado=Viaje.PLANEADO)

    def test_desactivar_viaje_lo_oculta_junto_con_sus_actividades(self):
        """
        Este método sirve para comprobar el borrado lógico: el viaje no se
        elimina de la base, pero deja de aparecer, igual que sus actividades.
        """
        # Se crea un viaje con una actividad dentro de sus fechas
        viaje = crear_viaje(self.usuario)
        ActividadesService().crear(
            self.usuario, viaje=viaje, nombre="Tour guiado", fecha=date(2026, 12, 12), hora=time(9, 0)
        )
        # Antes de desactivar, la actividad aparece en el listado
        self.assertEqual(ActividadesService().listar(self.usuario).count(), 1)
        # Se desactiva el viaje
        self.assertTrue(self.servicio.desactivar(self.usuario, viaje.pk))
        # El viaje ya no aparece en el listado
        self.assertEqual(self.servicio.listar(self.usuario).count(), 0)
        # Sus actividades tampoco aparecen
        self.assertEqual(ActividadesService().listar(self.usuario).count(), 0)
        # Pero el registro sigue existiendo en la base, marcado como inactivo
        self.assertFalse(Viaje.objects.get(pk=viaje.pk).activo)
