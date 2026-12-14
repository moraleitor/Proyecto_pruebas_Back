from tests.integration.base import ApiTestCase


class ContratoViajesTests(ApiTestCase):

    def test_crear_viaje_cumple_contrato(self):
        # Preparar: usuaria con sesión iniciada
        ana = self.cliente_de("ana_01")

        # Actuar: crear un viaje
        respuesta = ana.post("/viajes/", {"nombre": "Viaje a Bogotá", "fecha_inicio": "2026-12-15", "fecha_fin": "2026-12-18", "presupuesto": "500000.00"}, format="json")

        # Verificar 1: 201 = creado
        self.assertEqual(respuesta.status_code, 201)
        datos = respuesta.json()

        # Verificar 2: campos exactos, ni más ni menos
        self.assertEqual(set(datos), {"id_viaje", "nombre", "fecha_inicio", "fecha_fin", "presupuesto", "estado", "activo"})

        # Verificar 3: tipo de cada campo
        self.assertIsInstance(datos["id_viaje"], int)
        self.assertIsInstance(datos["nombre"], str)
        self.assertRegex(datos["fecha_inicio"], r"^\d{4}-\d{2}-\d{2}$")  # fecha como texto: 2026-12-15
        self.assertRegex(datos["fecha_fin"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertRegex(datos["presupuesto"], r"^\d+\.\d{2}$")  # dinero como texto: 500000.00
        self.assertIn(datos["estado"], {"planeado", "en_curso", "finalizado", "cancelado"})
        self.assertIsInstance(datos["activo"], bool)

    def test_fechas_invertidas_devuelve_400(self):
        # Regla de negocio: la fecha final no puede ser antes de la inicial
        ana = self.cliente_de("ana_01")
        respuesta = ana.post("/viajes/", {"nombre": "Viaje malo", "fecha_inicio": "2026-12-20", "fecha_fin": "2026-12-10"}, format="json")
        self.assertEqual(respuesta.status_code, 400)
        self.assertEqual(set(respuesta.json()), {"detail"})

    def test_viaje_inexistente_devuelve_404(self):
        # Un id que no existe responde 404
        ana = self.cliente_de("ana_01")
        respuesta = ana.get("/viajes/99999/")
        self.assertEqual(respuesta.status_code, 404)
        self.assertEqual(set(respuesta.json()), {"detail"})