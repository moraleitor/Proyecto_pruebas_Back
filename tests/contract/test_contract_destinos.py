from tests.integration.base import ApiTestCase


class ContratoDestinosTests(ApiTestCase):

    def test_crear_destino_cumple_contrato(self):
        # Preparar: usuaria con sesión y un viaje
        ana = self.cliente_de("ana_01")
        id_viaje = self.crear_viaje_api(ana)["id_viaje"]

        # Actuar: crear un destino con coordenadas
        respuesta = ana.post("/destinos/", {"viaje": id_viaje, "nombre": "Centro Histórico", "latitud": "10.423000", "longitud": "-75.551000"}, format="json")

        # Verificar 1: 201 = creado
        self.assertEqual(respuesta.status_code, 201)
        datos = respuesta.json()

        # Verificar 2: campos exactos
        self.assertEqual(set(datos), {"id_destino", "viaje", "nombre", "latitud", "longitud", "activo"})

        # Verificar 3: tipos
        self.assertIsInstance(datos["id_destino"], int)
        self.assertIsInstance(datos["viaje"], int)
        self.assertIsInstance(datos["nombre"], str)
        self.assertRegex(datos["latitud"], r"^-?\d+\.\d{6}$")  # coordenada como texto: 10.423000
        self.assertRegex(datos["longitud"], r"^-?\d+\.\d{6}$")  # el - es opcional: -75.551000
        self.assertIsInstance(datos["activo"], bool)

    def test_sin_coordenadas_llegan_en_null(self):
        # Las coordenadas son opcionales: si no se envían, llegan como null (no desaparecen)
        ana = self.cliente_de("ana_01")
        id_viaje = self.crear_viaje_api(ana)["id_viaje"]
        respuesta = ana.post("/destinos/", {"viaje": id_viaje, "nombre": "Getsemaní"}, format="json")
        self.assertEqual(respuesta.status_code, 201)
        self.assertIsNone(respuesta.json()["latitud"])
        self.assertIsNone(respuesta.json()["longitud"])

    def test_latitud_fuera_de_rango_devuelve_400(self):
        # La latitud va de -90 a 90; el error llega como {"latitud": ["mensaje"]}
        ana = self.cliente_de("ana_01")
        id_viaje = self.crear_viaje_api(ana)["id_viaje"]
        respuesta = ana.post("/destinos/", {"viaje": id_viaje, "nombre": "Lugar raro", "latitud": "95.0"}, format="json")
        self.assertEqual(respuesta.status_code, 400)
        self.assertIsInstance(respuesta.json()["latitud"], list)

    def test_destino_inexistente_devuelve_404(self):
        ana = self.cliente_de("ana_01")
        respuesta = ana.get("/destinos/99999/")
        self.assertEqual(respuesta.status_code, 404)
        self.assertEqual(set(respuesta.json()), {"detail"})