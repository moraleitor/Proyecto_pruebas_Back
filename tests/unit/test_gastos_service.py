"""
Pruebas unitarias del servicio de gastos (presupuesto, aprobación y resumen).
"""

from datetime import date
from decimal import Decimal

from django.test import TestCase

from apps.models import Gasto
from apps.service.gastos_service.gastos_service import GastosService
from tests.fabricas import crear_usuario, crear_viaje


class GastosServiceTests(TestCase):
    """
    Esta clase sirve para probar el seguimiento del presupuesto y el flujo de aprobación.
    """

    def setUp(self):
        """
        Este método sirve para preparar un usuario, un viaje de 1.000.000 y el servicio.
        """
        # Usuario dueño del viaje
        self.usuario = crear_usuario()
        # Viaje del 10 al 20 de diciembre (11 días) con un presupuesto de 1.000.000
        self.viaje = crear_viaje(self.usuario)
        # Servicio de gastos con su repositorio real
        self.servicio = GastosService()

    def registrar(self, descripcion, categoria, monto):
        """
        Este método sirve para registrar un gasto en el viaje de la prueba sin repetir código.
        """
        # Se llama al servicio con los datos mínimos de un gasto
        return self.servicio.crear(
            self.usuario,
            viaje=self.viaje,
            descripcion=descripcion,
            categoria=categoria,
            monto=Decimal(monto),
            fecha=date(2026, 12, 10),
        )

    def test_gasto_que_supera_el_presupuesto_queda_pendiente_y_se_aprueba(self):
        """
        Este método sirve para comprobar el flujo de aprobación: un gasto que
        excede el presupuesto queda pendiente y el dueño decide sobre él.
        """
        # Un gasto que cabe en el presupuesto queda aprobado automáticamente
        primero = self.registrar("Hotel", "Hospedaje", "600000.00")
        self.assertEqual(primero.estado_aprobacion, Gasto.APROBADO)
        # Un segundo gasto que haría superar el millón queda pendiente
        segundo = self.registrar("Tour privado", "Entretenimiento", "500000.00")
        self.assertEqual(segundo.estado_aprobacion, Gasto.PENDIENTE)
        # Mientras está pendiente no suma al total ejecutado
        resumen = self.servicio.resumen_presupuesto(self.usuario, self.viaje.pk)
        self.assertEqual(resumen["total_ejecutado"], Decimal("600000.00"))
        self.assertEqual(resumen["total_pendiente"], Decimal("500000.00"))
        # El dueño aprueba el gasto pendiente
        aprobado = self.servicio.decidir(self.usuario, segundo.pk, Gasto.APROBADO)
        self.assertEqual(aprobado.estado_aprobacion, Gasto.APROBADO)
        # Ahora sí suma al total ejecutado (supera el presupuesto, pero fue autorizado)
        resumen = self.servicio.resumen_presupuesto(self.usuario, self.viaje.pk)
        self.assertEqual(resumen["total_ejecutado"], Decimal("1100000.00"))
        # Un gasto que ya no está pendiente no se puede volver a decidir
        with self.assertRaises(ValueError):
            self.servicio.decidir(self.usuario, segundo.pk, Gasto.RECHAZADO)

    def test_resumen_calcula_porcentaje_alerta_y_promedio(self):
        """
        Este método sirve para comprobar los cálculos del presupuesto: porcentaje
        usado, alerta al llegar al 80 %, totales por categoría y promedio diario.
        """
        # Con la mitad del presupuesto gastada no hay alerta
        self.registrar("Hotel", "Hospedaje", "500000.00")
        resumen = self.servicio.resumen_presupuesto(self.usuario, self.viaje.pk)
        self.assertEqual(resumen["porcentaje_usado"], Decimal("50.00"))
        self.assertFalse(resumen["alerta"])
        # Al llegar a 800.000 (80 %) se activa la alerta
        self.registrar("Bus", "Transporte", "300000.00")
        resumen = self.servicio.resumen_presupuesto(self.usuario, self.viaje.pk)
        self.assertEqual(resumen["porcentaje_usado"], Decimal("80.00"))
        self.assertTrue(resumen["alerta"])
        # El viaje dura 11 días, así que el promedio es 800.000 / 11
        self.assertEqual(resumen["dias_viaje"], 11)
        self.assertEqual(resumen["gasto_promedio_diario"], Decimal("72727.27"))
        # El resumen por categoría trae una fila por cada categoría, en orden alfabético
        categorias = [fila["categoria"] for fila in resumen["por_categoria"]]
        self.assertEqual(categorias, ["Hospedaje", "Transporte"])
