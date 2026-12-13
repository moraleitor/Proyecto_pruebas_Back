"""
Pruebas unitarias del servicio de viajes (fechas, estados y borrado lógico).
"""
from datetime import date, time  # fechas y horas de ejemplo

from decimal import Decimal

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

        # Se intenta crear un viaje que termina antes de empezar.
        with self.assertRaisesMessage(
            ValueError,
            "La fecha final no puede ser anterior a la fecha inicial."
        ):
            self.servicio.crear(
                self.usuario,
                nombre="Viaje inválido",
                fecha_inicio=date(2026, 12, 20),
                fecha_fin=date(2026, 12, 10),
            )

    def test_estado_solo_avanza_por_transiciones_permitidas(self):
        """
        Comprueba el flujo de estados: planeado, en curso
        y finalizado; y que un viaje finalizado no pueda volver atrás.
        """

        # Se crea un viaje que empieza en estado planeado.
        viaje = crear_viaje(self.usuario)

        # De planeado se puede pasar a en curso.
        en_curso = self.servicio.actualizar(
            self.usuario,
            viaje.pk,
            estado=Viaje.EN_CURSO
        )

        self.assertEqual(
            en_curso.estado,
            Viaje.EN_CURSO
        )

        # De en curso se puede pasar a finalizado.
        final = self.servicio.actualizar(
            self.usuario,
            viaje.pk,
            estado=Viaje.FINALIZADO
        )

        self.assertEqual(
            final.estado,
            Viaje.FINALIZADO
        )

        # De finalizado no se puede regresar a planeado.
        with self.assertRaisesMessage(
            ValueError,
            "No se puede pasar el viaje de 'finalizado' a 'planeado'."
        ):
            self.servicio.actualizar(
                self.usuario,
                viaje.pk,
                estado=Viaje.PLANEADO
            )

        # Se comprueba que el estado finalizado se conserva.
        viaje.refresh_from_db()

        self.assertEqual(
            viaje.estado,
            Viaje.FINALIZADO
        )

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

    def test_crear_rechaza_presupuesto_negativo(self):
        
        #Comprueba que no se pueda crear un viaje
        #con un presupuesto negativo.

        # Se registra la cantidad inicial de viajes.
        cantidad_inicial = Viaje.objects.count()

        # El servicio debe rechazar el presupuesto negativo.
        with self.assertRaisesMessage(
            ValueError,
            "El presupuesto no puede ser negativo."
        ):
            self.servicio.crear(
                self.usuario,
                nombre="Viaje a Medellin",
                fecha_inicio=date(2026, 12, 10),
                fecha_fin=date(2026, 12, 20),
                presupuesto=Decimal("-1000.00")
            )

        # No debe quedar ningún viaje nuevo en la base.
        self.assertEqual(
            Viaje.objects.count(),
            cantidad_inicial
        )

    def test_crear_permite_presupuesto_cero(self):
        """
        Comprueba que un usuario pueda planear un viaje
        sin asignar dinero inicialmente.
        """

        viaje = self.servicio.crear(
            self.usuario,
            nombre="Viaje sin presupuesto",
            fecha_inicio=date(2026, 12, 10),
            fecha_fin=date(2026, 12, 20),
            presupuesto=Decimal("0.00")
        )

        # Se consultan los datos realmente guardados.
        viaje.refresh_from_db()

        self.assertEqual(
            viaje.presupuesto,
            Decimal("0.00")
        )

        self.assertEqual(
            viaje.estado,
            Viaje.PLANEADO
        )

        self.assertEqual(
            viaje.usuario_id,
            self.usuario.pk
        )

        self.assertTrue(viaje.activo)

    def test_crear_permite_viaje_de_un_solo_dia(self):
        """
        Comprueba que un viaje pueda comenzar
        y terminar el mismo día.
        """

        fecha = date(2026, 12, 12)

        viaje = self.servicio.crear(
            self.usuario,
            nombre="Viaje de un dia",
            fecha_inicio=fecha,
            fecha_fin=fecha,
            presupuesto=Decimal("50000.00")
        )

        # Se verifica la información persistida.
        viaje.refresh_from_db()

        self.assertEqual(viaje.fecha_inicio, fecha)
        self.assertEqual(viaje.fecha_fin, fecha)
        self.assertEqual(viaje.estado, Viaje.PLANEADO)
        self.assertTrue(viaje.activo)

    def test_actualizar_rechaza_fechas_invalidas(self):

        # Comprueba que no se pueda actualizar un viaje
        # dejando la fecha final antes de la inicial.

        viaje = crear_viaje(self.usuario)

        fecha_original = viaje.fecha_fin

        with self.assertRaisesMessage(
            ValueError,
            "La fecha final no puede ser anterior a la fecha inicial."
        ):
            self.servicio.actualizar(
                self.usuario,
                viaje.pk,
                fecha_fin=date(2026, 12, 9)
            )

        # La fecha original debe permanecer intacta.
        viaje.refresh_from_db()

        self.assertEqual(
            viaje.fecha_fin,
            fecha_original
        )

    def test_actualizar_rechaza_presupuesto_negativo(self):

        # Comprueba que el presupuesto de un viaje
        # existente no pueda convertirse en negativo.

        viaje = crear_viaje(self.usuario)

        presupuesto_original = viaje.presupuesto

        with self.assertRaisesMessage(
            ValueError,
            "El presupuesto no puede ser negativo."
        ):
            self.servicio.actualizar(
                self.usuario,
                viaje.pk,
                presupuesto=Decimal("-50000.00")
            )

        # Se comprueba que el presupuesto no cambió.
        viaje.refresh_from_db()

        self.assertEqual(
            viaje.presupuesto,
            presupuesto_original
        )

    def test_actualizar_permite_presupuesto_valido(self):

        # Comprueba que el propietario pueda modificar
        # correctamente el presupuesto de su viaje.

        viaje = crear_viaje(self.usuario)

        nuevo_presupuesto = Decimal("1500000.00")

        actualizado = self.servicio.actualizar(
            self.usuario,
            viaje.pk,
            presupuesto=nuevo_presupuesto
        )

        self.assertIsNotNone(actualizado)

        viaje.refresh_from_db()

        self.assertEqual(
            viaje.presupuesto,
            nuevo_presupuesto
        )

        # Los demás datos deben mantenerse.
        self.assertEqual(
            viaje.usuario_id,
            self.usuario.pk
        )

        self.assertEqual(
            viaje.estado,
            Viaje.PLANEADO
        )

        self.assertTrue(viaje.activo)

    def test_crear_asigna_presupuesto_por_defecto(self):

        # Comprueba que el sistema asigne un presupuesto
        # de cero cuando el usuario no lo proporciona.

        viaje = self.servicio.crear(
            self.usuario,
            nombre="Viaje por planear",
            fecha_inicio=date(2026, 12, 10),
            fecha_fin=date(2026, 12, 20)
        )

        viaje.refresh_from_db()

        self.assertEqual(
            viaje.presupuesto,
            Decimal("0.00")
        )

        self.assertEqual(
            viaje.estado,
            Viaje.PLANEADO
        )

        self.assertTrue(viaje.activo)

    def test_crear_rechaza_estado_inicial_distinto_planeado(self):
        """
        Comprueba que un viaje nuevo no pueda comenzar
        en curso, finalizado o cancelado.
        """

        cantidad_inicial = Viaje.objects.count()

        estados_invalidos = [
            Viaje.EN_CURSO,
            Viaje.FINALIZADO,
            Viaje.CANCELADO,
        ]

        for estado in estados_invalidos:

            with self.subTest(estado=estado):

                with self.assertRaisesMessage(
                    ValueError,
                    "Un viaje nuevo siempre inicia en estado planeado."
                ):
                    self.servicio.crear(
                        self.usuario,
                        nombre="Viaje con estado incorrecto",
                        fecha_inicio=date(2026, 12, 10),
                        fecha_fin=date(2026, 12, 20),
                        estado=estado
                    )

                # No se deben almacenar viajes inválidos.
                self.assertEqual(
                    Viaje.objects.count(),
                    cantidad_inicial
                )

    def test_cancelar_viaje_planeado(self):
        """
        Comprueba que un viaje planeado pueda
        cancelarse sin eliminar su registro.
        """

        viaje = crear_viaje(
            self.usuario,
            estado=Viaje.PLANEADO
        )

        actualizado = self.servicio.actualizar(
            self.usuario,
            viaje.pk,
            estado=Viaje.CANCELADO
        )

        self.assertIsNotNone(actualizado)

        viaje.refresh_from_db()

        self.assertEqual(
            viaje.estado,
            Viaje.CANCELADO
        )

        # Cancelar no equivale a eliminar el viaje.
        self.assertTrue(viaje.activo)

        self.assertEqual(
            viaje.usuario_id,
            self.usuario.pk
        )

    def test_cancelar_viaje_en_curso(self):
        """
        Comprueba que un viaje en curso
        pueda pasar al estado cancelado.
        """

        viaje = crear_viaje(
            self.usuario,
            estado=Viaje.EN_CURSO
        )

        actualizado = self.servicio.actualizar(
            self.usuario,
            viaje.pk,
            estado=Viaje.CANCELADO
        )

        self.assertIsNotNone(actualizado)

        viaje.refresh_from_db()

        self.assertEqual(
            viaje.estado,
            Viaje.CANCELADO
        )

        self.assertTrue(viaje.activo)

    def test_no_reactivar_viaje_cancelado(self):
        """
        Comprueba que un viaje cancelado no pueda
        regresar a otro estado.
        """

        viaje = crear_viaje(
            self.usuario,
            estado=Viaje.CANCELADO
        )

        estados_invalidos = [
            Viaje.PLANEADO,
            Viaje.EN_CURSO,
            Viaje.FINALIZADO,
        ]

        for estado in estados_invalidos:

            with self.subTest(estado=estado):

                # Se comprueba el mensaje correspondiente
                # a cada transición inválida.
                with self.assertRaisesMessage(
                    ValueError,
                    f"No se puede pasar el viaje de "
                    f"'{Viaje.CANCELADO}' a '{estado}'."
                ):
                    self.servicio.actualizar(
                        self.usuario,
                        viaje.pk,
                        estado=estado
                    )

                # El estado original debe permanecer.
                viaje.refresh_from_db()

                self.assertEqual(
                    viaje.estado,
                    Viaje.CANCELADO
                )

                self.assertTrue(viaje.activo)

    def test_no_cambiar_estado_de_viaje_finalizado(self):
        """
        Comprueba que un viaje finalizado
        no pueda regresar a otro estado.
        """

        viaje = crear_viaje(
            self.usuario,
            estado=Viaje.FINALIZADO
        )

        estados_invalidos = [
            Viaje.PLANEADO,
            Viaje.EN_CURSO,
            Viaje.CANCELADO,
        ]

        for estado in estados_invalidos:

            with self.subTest(estado=estado):

                # Se verifica el mensaje correspondiente
                # a la transición que se intenta realizar.
                with self.assertRaisesMessage(
                    ValueError,
                    f"No se puede pasar el viaje de "
                    f"'{Viaje.FINALIZADO}' a '{estado}'."
                ):
                    self.servicio.actualizar(
                        self.usuario,
                        viaje.pk,
                        estado=estado
                    )

                # Se comprueba que el estado no cambió.
                viaje.refresh_from_db()

                self.assertEqual(
                    viaje.estado,
                    Viaje.FINALIZADO
                )

                self.assertTrue(viaje.activo)

    def test_actualizar_rechaza_fecha_fin_con_actividades_fuera(self):
        """
        Comprueba que no se pueda reducir la duración
        de un viaje dejando actividades activas fuera
        de su nuevo periodo.
        """

        viaje = crear_viaje(
            self.usuario,
            fecha_inicio=date(2026, 12, 10),
            fecha_fin=date(2026, 12, 20)
        )

        # Se registra una actividad dentro del periodo original.
        actividad = ActividadesService().crear(
            self.usuario,
            viaje=viaje,
            nombre="Tour guiado",
            fecha=date(2026, 12, 18),
            hora=time(9, 0)
        )

        fecha_fin_original = viaje.fecha_fin
        fecha_actividad_original = actividad.fecha

        # Se intenta reducir el periodo del viaje.
        # La nueva fecha final dejaría la actividad fuera.
        with self.assertRaisesMessage(
            ValueError,
            "No se pueden modificar las fechas del viaje "
            "porque existen actividades activas fuera del nuevo periodo."
        ):
            self.servicio.actualizar(
                self.usuario,
                viaje.pk,
                fecha_fin=date(2026, 12, 15)
            )

        # Se comprueba que los datos originales se conservaron.
        viaje.refresh_from_db()
        actividad.refresh_from_db()

        self.assertEqual(
            viaje.fecha_fin,
            fecha_fin_original
        )

        self.assertEqual(
            actividad.fecha,
            fecha_actividad_original
        )

        self.assertEqual(
            actividad.viaje_id,
            viaje.pk
        )

        self.assertTrue(viaje.activo)
        self.assertTrue(actividad.activo)


