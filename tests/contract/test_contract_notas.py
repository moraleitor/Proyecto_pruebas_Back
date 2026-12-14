from tests.integration.base import ApiTestCase



class ContratoNotasTests(ApiTestCase):

    def test_crear_nota_cumple_contrato(self):
        # Preparar: usuario con sesión y un viaje
        ana = self.cliente_de("ana_01")
        id_viaje = self.crear_viaje_api(ana)["id_viaje"]

        # Actuar: crear la nota
        respuesta = ana.post("/notas/", {"viaje": id_viaje, "contenido": "Comprar bloqueador"}, format="json")

        # Verificar 1: código HTTP
        self.assertEqual(respuesta.status_code, 201)
        datos = respuesta.json()
        # Verificar 2: campos exactos, ni más ni menos
        self.assertEqual(set(datos), {"id_nota", "viaje", "contenido", "es_pendiente", "completada", "activo"})
        # Verificar 3: tipo de cada campo
        self.assertIsInstance(datos["id_nota"], int)
        self.assertIsInstance(datos["viaje"], int)
        self.assertIsInstance(datos["contenido"], str)
        self.assertIsInstance(datos["es_pendiente"], bool)
        self.assertIsInstance(datos["completada"], bool)
        self.assertIsInstance(datos["activo"], bool)

    def test_nota_inexistente_devuelve_404(self):
        ana = self.cliente_de("ana_01")
        respuesta = ana.get("/notas/99999/")
        self.assertEqual(respuesta.status_code, 404)
        self.assertEqual(set(respuesta.json()), {"detail"})

    def test_sin_token_devuelve_401(self):
        respuesta = self.cliente.get("/notas/")
        self.assertEqual(respuesta.status_code, 401)
        self.assertEqual(set(respuesta.json()), {"detail"})