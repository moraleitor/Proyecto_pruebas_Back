from tests.integration.base import ApiTestCase


class ContratoSitiosCulturalesTests(ApiTestCase):

    def crear_destino(self, ana):
        # Un sitio cultural necesita un destino, y el destino necesita un viaje
        id_viaje = self.crear_viaje_api(ana)["id_viaje"]
        destino = ana.post("/destinos/", {"viaje": id_viaje, "nombre": "Centro"}, format="json")
        return id_viaje, destino.json()["id_destino"]

    def test_crear_sitio_cumple_contrato(self):
        # Preparar: usuaria con sesión, viaje y destino
        ana = self.cliente_de("ana_01")
        id_viaje, id_destino = self.crear_destino(ana)

        # Actuar: crear un sitio cultural en el destino
        respuesta = ana.post("/sitios_culturales/", {"destino": id_destino, "nombre": "Castillo San Felipe", "tipo": "patrimonio"}, format="json")

        # Verificar 1: 201 = creado
        self.assertEqual(respuesta.status_code, 201)
        datos = respuesta.json()

        # Verificar 2: campos exactos
        self.assertEqual(set(datos), {"id_sitio", "viaje", "destino", "nombre", "tipo", "descripcion", "activo"})

        # Verificar 3: tipos
        self.assertIsInstance(datos["id_sitio"], int)
        self.assertIsInstance(datos["destino"], int)
        self.assertIsInstance(datos["nombre"], str)
        self.assertIn(datos["tipo"], {"patrimonio", "fiesta", "gastronomia", "tradicion"})
        self.assertIsInstance(datos["descripcion"], str)
        self.assertIsInstance(datos["activo"], bool)
        # "viaje" no se envía: la API lo calcula a partir del destino
        self.assertEqual(datos["viaje"], id_viaje)

    def test_tipo_no_permitido_devuelve_400(self):
        # Solo hay 4 tipos; el error llega como {"tipo": ["mensaje"]}
        ana = self.cliente_de("ana_01")
        id_viaje, id_destino = self.crear_destino(ana)
        respuesta = ana.post("/sitios_culturales/", {"destino": id_destino, "nombre": "Museo", "tipo": "museo"}, format="json")
        self.assertEqual(respuesta.status_code, 400)
        self.assertIsInstance(respuesta.json()["tipo"], list)

    def test_sitio_inexistente_devuelve_404(self):
        ana = self.cliente_de("ana_01")
        respuesta = ana.get("/sitios_culturales/99999/")
        self.assertEqual(respuesta.status_code, 404)
        self.assertEqual(set(respuesta.json()), {"detail"})