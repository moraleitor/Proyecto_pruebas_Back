from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.viajes.service.viajes_service import ViajesService
from apps.usuarios.models import Usuario
from apps.destinos.models import Destino


class ViajesServiceTests(TestCase):

    def setUp(self):
        self.service = ViajesService()
        self.usuario = Usuario.objects.create(usuario_nombre="Ana", usuario_email="ana@example.com")
        self.destino = Destino.objects.create(destino_nombre="Santa Marta", destino_pais="Colombia")

    def datos(self, extra=None):
        datos = {
            "viaje_titulo": "Vacaciones de fin de año",
            "viaje_fecha_inicio": date(2026, 12, 10),
            "viaje_fecha_fin": date(2026, 12, 20),
            "viaje_presupuesto": Decimal("1500000.00"),
        }
        datos["usuario"] = self.usuario
        datos["destino"] = self.destino
        datos.update(extra or {})
        return datos

    def test_crear_asigna_estado_activo(self):
        obj = self.service.create_viaje(**self.datos())
        self.assertEqual(obj.viaje_estado, "1")
        self.assertIsNotNone(self.service.get_viaje_id(obj.pk))

    def test_rechaza_fechas_invertidas(self):
        with self.assertRaises(ValueError):
            self.service.create_viaje(**self.datos({"viaje_fecha_fin": date(2026, 12, 1)}))

    def test_rechaza_presupuesto_negativo(self):
        with self.assertRaises(ValueError):
            self.service.create_viaje(**self.datos({"viaje_presupuesto": Decimal("-1")}))

    def test_actualizar(self):
        obj = self.service.create_viaje(**self.datos())
        datos = self.datos({"viaje_titulo": "Viaje actualizado"})
        actualizado = self.service.update_viaje(obj.pk, **datos)
        self.assertEqual(actualizado.viaje_titulo, "Viaje actualizado")

    def test_desactivar_y_no_permitir_actualizar(self):
        obj = self.service.create_viaje(**self.datos())
        self.assertTrue(self.service.deactivate_viaje(obj.pk))
        self.assertEqual(self.service.get_viaje_id(obj.pk).viaje_estado, "0")
        with self.assertRaises(ValueError):
            self.service.update_viaje(obj.pk, **self.datos())

    def test_desactivar_inexistente(self):
        self.assertFalse(self.service.deactivate_viaje(9999))


class ViajesApiTests(TestCase):

    def setUp(self):
        self.client = APIClient()
        get_user_model().objects.create_user(username="tester", password="clave-de-prueba-123")
        self.usuario = Usuario.objects.create(usuario_nombre="Ana", usuario_email="ana@example.com")
        self.destino = Destino.objects.create(destino_nombre="Santa Marta", destino_pais="Colombia")

    def autenticar(self):
        respuesta = self.client.post(
            "/api/token/", {"username": "tester", "password": "clave-de-prueba-123"}, format="json"
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {respuesta.data['access']}")

    def datos(self):
        datos = {
            "viaje_titulo": "Vacaciones de fin de año",
            "viaje_fecha_inicio": "2026-12-10",
            "viaje_fecha_fin": "2026-12-20",
            "viaje_presupuesto": "1500000.00",
        }
        datos["usuario"] = self.usuario.pk
        datos["destino"] = self.destino.pk
        return datos

    def test_requiere_autenticacion(self):
        self.assertEqual(self.client.get("/viajes/").status_code, 401)

    def test_crear_y_listar(self):
        self.autenticar()
        creado = self.client.post("/viajes/", self.datos(), format="json")
        self.assertEqual(creado.status_code, 201, creado.data)
        listado = self.client.get("/viajes/")
        self.assertEqual(listado.status_code, 200)
        self.assertEqual(len(listado.data), 1)

    def test_detalle_inexistente(self):
        self.autenticar()
        self.assertEqual(self.client.get("/viajes/9999/").status_code, 404)

    def test_actualizar_y_desactivar(self):
        self.autenticar()
        creado = self.client.post("/viajes/", self.datos(), format="json")
        id = creado.data["viaje_id"]
        datos = self.datos()
        datos["viaje_titulo"] = "Viaje actualizado"
        actualizado = self.client.put(f"/viajes/{id}/", datos, format="json")
        self.assertEqual(actualizado.status_code, 200, actualizado.data)
        self.assertEqual(self.client.delete(f"/viajes/{id}/").status_code, 204)
        self.assertEqual(self.client.get(f"/viajes/{id}/").data["viaje_estado"], "0")
