"""
Prueba de integración del flujo de gastos: presupuesto, alerta, aprobación y resumen.
"""

from tests.integration.base import ApiTestCase


class GastosApiTests(ApiTestCase):
    """
    Esta clase sirve para probar de punta a punta el seguimiento del presupuesto.
    """

    def gasto(self, id_viaje, descripcion, categoria, monto):
        """
        Este método sirve para armar los datos de un gasto sin repetir texto.
        """
        # Se devuelve el diccionario que espera el endpoint /gastos/
        return {
            "viaje": id_viaje,
            "descripcion": descripcion,
            "categoria": categoria,
            "monto": monto,
            "fecha": "2026-12-10",
        }

    def test_flujo_de_gastos_con_alerta_aprobacion_y_resumen(self):
        """
        Este método sirve para comprobar la alerta del 80 %, el gasto pendiente
        por exceder el presupuesto, la decisión del dueño y el resumen final.
        """
        # Ana y Beto inician sesión; Ana crea un viaje con presupuesto de 1.000.000
        ana = self.cliente_de("ana_01")
        beto = self.cliente_de("beto_01")
        id_viaje = self.crear_viaje_api(ana)["id_viaje"]
        # Un gasto del 60 % queda aprobado y todavía no activa la alerta
        primero = ana.post("/gastos/", self.gasto(id_viaje, "Hotel", "Hospedaje", "600000.00"), format="json")
        self.assertEqual(primero.status_code, 201, primero.data)
        self.assertEqual(primero.data["estado_aprobacion"], "aprobado")
        self.assertFalse(primero.data["alerta_presupuesto"])
        # Con un segundo gasto se llega al 90 % y se activa la alerta
        segundo = ana.post("/gastos/", self.gasto(id_viaje, "Bus", "Transporte", "300000.00"), format="json")
        self.assertEqual(segundo.data["estado_aprobacion"], "aprobado")
        self.assertTrue(segundo.data["alerta_presupuesto"])
        # Un tercer gasto que excede el presupuesto queda pendiente de aprobación
        tercero = ana.post("/gastos/", self.gasto(id_viaje, "Cena", "Comida", "200000.00"), format="json")
        self.assertEqual(tercero.data["estado_aprobacion"], "pendiente")
        id_pendiente = tercero.data["id_gasto"]
        # Los datos mal formados se rechazan: monto en cero y categoría con números
        self.assertEqual(
            ana.post("/gastos/", self.gasto(id_viaje, "Nada", "Comida", "0"), format="json").status_code, 400
        )
        self.assertEqual(
            ana.post("/gastos/", self.gasto(id_viaje, "Algo", "123", "1000.00"), format="json").status_code, 400
        )
        # Beto, que no es el dueño del viaje, no puede decidir sobre el gasto
        ajeno = beto.post(f"/gastos/{id_pendiente}/decision/", {"decision": "aprobado"}, format="json")
        self.assertEqual(ajeno.status_code, 404)
        # Una decisión que no es aprobar ni rechazar es inválida
        invalida = ana.post(f"/gastos/{id_pendiente}/decision/", {"decision": "quizas"}, format="json")
        self.assertEqual(invalida.status_code, 400)
        # Ana, la dueña, aprueba el gasto pendiente
        decision = ana.post(f"/gastos/{id_pendiente}/decision/", {"decision": "aprobado"}, format="json")
        self.assertEqual(decision.status_code, 200)
        self.assertEqual(decision.data["estado_aprobacion"], "aprobado")
        # Decidir otra vez sobre el mismo gasto ya no es posible
        repetida = ana.post(f"/gastos/{id_pendiente}/decision/", {"decision": "rechazado"}, format="json")
        self.assertEqual(repetida.status_code, 400)
        # El resumen refleja los tres gastos aprobados, que superan el presupuesto
        resumen = ana.get(f"/gastos/resumen/{id_viaje}/")
        self.assertEqual(resumen.status_code, 200)
        self.assertEqual(resumen.data["total_ejecutado"], "1100000.00")
        self.assertEqual(resumen.data["porcentaje_usado"], "110.00")
        self.assertTrue(resumen.data["alerta"])
        self.assertEqual(len(resumen.data["por_categoria"]), 3)
        # Al finalizar el viaje ya no se aceptan gastos nuevos
        ana.patch(f"/viajes/{id_viaje}/", {"estado": "en_curso"}, format="json")
        ana.patch(f"/viajes/{id_viaje}/", {"estado": "finalizado"}, format="json")
        cerrado = ana.post("/gastos/", self.gasto(id_viaje, "Tarde", "Comida", "1000.00"), format="json")
        self.assertEqual(cerrado.status_code, 400)
