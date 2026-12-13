"""
Pruebas unitarias del servicio de actividades (fechas y estado del viaje).
"""

#timedelta nos permite calcular el día anterior a la fecha inicial sin depender de una fecha escrita manualmente.
from datetime import date, time, timedelta

from django.test import TestCase

from apps.models import Actividad, Viaje

from apps.service.actividades_service.actividades_service import ActividadesService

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

    def test_crear_actividad_en_fecha_inicial(self):
        """
        Comprueba que una actividad pueda realizarse
        exactamente el primer día del viaje.
        """

        viaje = crear_viaje(self.usuario)

        actividad = self.servicio.crear(
            self.usuario,
            viaje=viaje,
            nombre="Actividad de bienvenida",
            fecha=viaje.fecha_inicio,
            hora=time(9, 0)
        )

        # Se consultan los datos realmente almacenados.
        actividad.refresh_from_db()

        self.assertEqual(
            actividad.fecha,
            viaje.fecha_inicio
        )

        self.assertEqual(
            actividad.viaje_id,
            viaje.pk
        )

        self.assertEqual(
            actividad.hora,
            time(9, 0)
        )

        self.assertTrue(actividad.activo)

    def test_crear_actividad_en_fecha_final(self):
        """
        Comprueba que una actividad pueda realizarse
        exactamente el último día del viaje.
        """

        viaje = crear_viaje(self.usuario)

        actividad = self.servicio.crear(
            self.usuario,
            viaje=viaje,
            nombre="Actividad de despedida",
            fecha=viaje.fecha_fin,
            hora=time(15, 0)
        )

        # Se verifica que la actividad se haya guardado.
        actividad.refresh_from_db()

        self.assertEqual(
            actividad.fecha,
            viaje.fecha_fin
        )

        self.assertEqual(
            actividad.viaje_id,
            viaje.pk
        )

        self.assertEqual(
            actividad.hora,
            time(15, 0)
        )

        self.assertTrue(actividad.activo)

    def test_crear_rechaza_fecha_anterior_al_viaje(self):
        """
        Comprueba que no se pueda registrar una
        actividad antes del inicio del viaje.
        """

        viaje = crear_viaje(self.usuario)

        cantidad_inicial = Actividad.objects.count()

        # Se calcula el día anterior al inicio.
        fecha_invalida = viaje.fecha_inicio - timedelta(days=1)

        with self.assertRaisesMessage(
            ValueError,
            "La fecha de la actividad debe estar dentro de las fechas del viaje."
        ):
            self.servicio.crear(
                self.usuario,
                viaje=viaje,
                nombre="Actividad anticipada",
                fecha=fecha_invalida,
                hora=time(9, 0)
            )

        # No debe almacenarse ninguna actividad inválida.
        self.assertEqual(
            Actividad.objects.count(),
            cantidad_inicial
        )


    def test_rechaza_actividad_en_viaje_finalizado(self):
        """
        Comprueba que no se puedan crear actividades
        en un viaje que ya ha finalizado.
        """

        viaje = crear_viaje(
            self.usuario,
            estado=Viaje.FINALIZADO
        )

        cantidad_inicial = Actividad.objects.count()

        # Aunque la fecha sea válida, el estado
        # finalizado debe impedir la creación.
        with self.assertRaisesMessage(
            ValueError,
            "No se pueden crear actividades en un viaje finalizado o cancelado."
        ):
            self.servicio.crear(
                self.usuario,
                viaje=viaje,
                nombre="Actividad en viaje finalizado",
                fecha=viaje.fecha_inicio,
                hora=time(9, 0)
            )

        # Se comprueba que no se guardó la actividad.
        self.assertEqual(
            Actividad.objects.count(),
            cantidad_inicial
        )


    def test_rechaza_actividad_en_viaje_desactivado(self):
        """
        Comprueba que no se puedan registrar actividades
        dentro de un viaje eliminado lógicamente.
        """

        viaje = crear_viaje(
            self.usuario,
            activo=False
        )

        cantidad_inicial = Actividad.objects.count()

        # El viaje existe en la base de datos,
        # pero ya no está disponible para el usuario.
        with self.assertRaisesMessage(
            ValueError,
            "El viaje no existe o no te pertenece."
        ):
            self.servicio.crear(
                self.usuario,
                viaje=viaje,
                nombre="Actividad en viaje inactivo",
                fecha=viaje.fecha_inicio,
                hora=time(10, 0)
            )

        # No debe almacenarse ninguna actividad.
        self.assertEqual(
            Actividad.objects.count(),
            cantidad_inicial
        )


    def test_actualizar_rechaza_fecha_fuera_del_viaje(self):
        """
        Comprueba que una actividad existente no pueda
        actualizarse con una fecha fuera del viaje.
        """

        viaje = crear_viaje(self.usuario)

        actividad = self.servicio.crear(
            self.usuario,
            viaje=viaje,
            nombre="Tour guiado",
            fecha=viaje.fecha_inicio,
            hora=time(9, 0)
        )

        fecha_original = actividad.fecha

        # Fechas inmediatamente fuera del periodo.
        fechas_invalidas = [
            viaje.fecha_inicio - timedelta(days=1),
            viaje.fecha_fin + timedelta(days=1)
        ]

        for fecha in fechas_invalidas:

            with self.subTest(fecha=fecha):

                with self.assertRaisesMessage(
                    ValueError,
                    "La fecha de la actividad debe estar dentro de las fechas del viaje."
                ):
                    self.servicio.actualizar(
                        self.usuario,
                        actividad.pk,
                        fecha=fecha
                    )

                # La fecha original debe permanecer intacta.
                actividad.refresh_from_db()

                self.assertEqual(
                    actividad.fecha,
                    fecha_original
                )


    def test_actualizar_actividad_con_datos_validos(self):
        """
        Comprueba que el propietario pueda actualizar
        correctamente los datos de una actividad.
        """

        viaje = crear_viaje(self.usuario)

        actividad = self.servicio.crear(
            self.usuario,
            viaje=viaje,
            nombre="Tour inicial",
            fecha=viaje.fecha_inicio,
            hora=time(9, 0)
        )

        actualizado = self.servicio.actualizar(
            self.usuario,
            actividad.pk,
            nombre="Tour actualizado",
            fecha=viaje.fecha_fin,
            hora=time(15, 30),
            descripcion="Nuevo recorrido cultural"
        )

        self.assertIsNotNone(actualizado)

        # Se consulta la información persistida.
        actividad.refresh_from_db()

        self.assertEqual(
            actividad.nombre,
            "Tour actualizado"
        )

        self.assertEqual(
            actividad.fecha,
            viaje.fecha_fin
        )

        self.assertEqual(
            actividad.hora,
            time(15, 30)
        )

        self.assertEqual(
            actividad.descripcion,
            "Nuevo recorrido cultural"
        )

        # La actualización no cambia el viaje asociado.
        self.assertEqual(
            actividad.viaje_id,
            viaje.pk
        )

        self.assertTrue(actividad.activo)




