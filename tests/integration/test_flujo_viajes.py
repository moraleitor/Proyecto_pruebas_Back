from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient


class FlujoViajesTests(TestCase):
    """Recorre todo el backend: token JWT y alta de un viaje con sus datos relacionados."""

    def setUp(self):
        self.client = APIClient()
        get_user_model().objects.create_user(username="tester", password="clave-de-prueba-123")

    def crear(self, ruta, datos):
        respuesta = self.client.post(f"/{ruta}/", datos, format="json")
        self.assertEqual(respuesta.status_code, 201, respuesta.data)
        return respuesta.data

    def test_flujo_completo(self):
        token = self.client.post(
            "/api/token/", {"username": "tester", "password": "clave-de-prueba-123"}, format="json"
        )
        self.assertEqual(token.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token.data['access']}")

        usuario = self.crear("usuarios", {"usuario_nombre": "Ana", "usuario_email": "ana@example.com"})
        destino = self.crear("destinos", {"destino_nombre": "Cartagena", "destino_pais": "Colombia"})
        viaje = self.crear("viajes", {
            "viaje_titulo": "Vacaciones", "viaje_fecha_inicio": "2026-12-10",
            "viaje_fecha_fin": "2026-12-20", "viaje_presupuesto": "2000000.00",
            "usuario": usuario["usuario_id"], "destino": destino["destino_id"],
        })
        self.crear("actividades", {
            "actividad_nombre": "Tour", "actividad_fecha": "2026-12-12", "viaje": viaje["viaje_id"],
        })
        self.crear("gastos", {
            "gasto_concepto": "Hotel", "gasto_monto": "400000.00",
            "gasto_fecha": "2026-12-10", "viaje": viaje["viaje_id"],
        })
        self.crear("notas", {"nota_titulo": "Pasaporte", "nota_contenido": "No olvidarlo", "viaje": viaje["viaje_id"]})
        self.crear("sitios_culturales", {
            "sitio_nombre": "Castillo San Felipe", "sitio_tipo": "Fortaleza", "destino": destino["destino_id"],
        })

        # Una actividad fuera de las fechas del viaje debe rechazarse (regla de negocio del service)
        fuera = self.client.post("/actividades/", {
            "actividad_nombre": "Fuera", "actividad_fecha": "2027-02-01", "viaje": viaje["viaje_id"],
        }, format="json")
        self.assertEqual(fuera.status_code, 400)
