from tests.integration.base import ApiTestCase


class ContratoActividadesTests(ApiTestCase):

    def test_crear_actividad_cumple_contrato(self):
        # Preparar: usuaria con sesión y un viaje (del 10 al 20 de diciembre de 2026)
        ana = self.cliente_de("ana_01")
        id_viaje = self.crear_viaje_api(ana)["id_viaje"]

        # Actuar: crear una actividad dentro de las fechas del viaje
        respuesta = ana.post("/actividades/", {"viaje": id_viaje, "nombre": "Tour guiado", "fecha": "2026-12-12", "hora": "09:00:00"}, format="json")

        # Verificar 1: 201 = creado
        self.assertEqual(respuesta.status_code, 201)
        datos = respuesta.json()

        # Verificar 2: campos exactos
        self.assertEqual(set(datos), {"id_actividad", "viaje", "nombre", "descripcion", "fecha", "hora", "activo"})

        # Verificar 3: tipos
        self.assertIsInstance(datos["id_actividad"], int)
        self.assertIsInstance(datos["viaje"], int)
        self.assertIsInstance(datos["nombre"], str)
        self.assertEqual(datos["descripcion"], "")  # sin descripción llega texto vacío, no null
        self.assertRegex(datos["fecha"], r"^\d{4}-\d{2}-\d{2}$")  # fecha como texto: 2026-12-12
        self.assertRegex(datos["hora"], r"^\d{2}:\d{2}:\d{2}$")  # hora como texto: 09:00:00
        self.assertIsInstance(datos["activo"], bool)

    def test_hora_invalida_devuelve_400(self):
        # Error de formato: llega como {"hora": ["mensaje"]}
        ana = self.cliente_de("ana_01")
        id_viaje = self.crear_viaje_api(ana)["id_viaje"]
        respuesta = ana.post("/actividades/", {"viaje": id_viaje, "nombre": "Cena", "fecha": "2026-12-12", "hora": "25:99"}, format="json")
        self.assertEqual(respuesta.status_code, 400)
        self.assertIsInstance(respuesta.json()["hora"], list)

    def test_fecha_fuera_del_viaje_devuelve_400(self):
        # Regla de negocio: la actividad debe estar dentro de las fechas del viaje
        ana = self.cliente_de("ana_01")
        id_viaje = self.crear_viaje_api(ana)["id_viaje"]
        respuesta = ana.post("/actividades/", {"viaje": id_viaje, "nombre": "Playa", "fecha": "2027-01-05", "hora": "10:00:00"}, format="json")
        self.assertEqual(respuesta.status_code, 400)
        self.assertEqual(set(respuesta.json()), {"detail"})

    def test_actividad_inexistente_devuelve_404(self):
        ana = self.cliente_de("ana_01")
        respuesta = ana.get("/actividades/99999/")
        self.assertEqual(respuesta.status_code, 404)
        self.assertEqual(set(respuesta.json()), {"detail"})