from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.destinos.service.destinos_service import DestinosService


class DestinosServiceTests(TestCase):

    def setUp(self):
        self.service = DestinosService()
        pass

    def datos(self, extra=None):
        datos = {
            "destino_nombre": "Cartagena",
            "destino_pais": "Colombia",
            "destino_ciudad": "Cartagena",
            "destino_descripcion": "Ciudad amurallada",
        }
        datos.update(extra or {})
        return datos

    def test_crear_asigna_estado_activo(self):
        obj = self.service.create_destino(**self.datos())
        self.assertEqual(obj.destino_estado, "1")
        self.assertIsNotNone(self.service.get_destino_id(obj.pk))

    def test_rechaza_duplicado_de_nombre(self):
        self.service.create_destino(**self.datos())
        with self.assertRaises(ValueError):
            self.service.create_destino(**self.datos({"destino_pais": "Otro pais"}))

    def test_actualizar(self):
        obj = self.service.create_destino(**self.datos())
        datos = self.datos({"destino_pais": "Francia"})
        actualizado = self.service.update_destino(obj.pk, **datos)
        self.assertEqual(actualizado.destino_pais, "Francia")

    def test_desactivar_y_no_permitir_actualizar(self):
        obj = self.service.create_destino(**self.datos())
        self.assertTrue(self.service.deactivate_destino(obj.pk))
        self.assertEqual(self.service.get_destino_id(obj.pk).destino_estado, "0")
        with self.assertRaises(ValueError):
            self.service.update_destino(obj.pk, **self.datos())

    def test_desactivar_inexistente(self):
        self.assertFalse(self.service.deactivate_destino(9999))


class DestinosApiTests(TestCase):

    def setUp(self):
        self.client = APIClient()
        get_user_model().objects.create_user(username="tester", password="clave-de-prueba-123")
        pass

    def autenticar(self):
        respuesta = self.client.post(
            "/api/token/", {"username": "tester", "password": "clave-de-prueba-123"}, format="json"
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {respuesta.data['access']}")

    def datos(self):
        datos = {
            "destino_nombre": "Cartagena",
            "destino_pais": "Colombia",
            "destino_ciudad": "Cartagena",
            "destino_descripcion": "Ciudad amurallada",
        }
        return datos

    def test_requiere_autenticacion(self):
        self.assertEqual(self.client.get("/destinos/").status_code, 401)

    def test_crear_y_listar(self):
        self.autenticar()
        creado = self.client.post("/destinos/", self.datos(), format="json")
        self.assertEqual(creado.status_code, 201, creado.data)
        listado = self.client.get("/destinos/")
        self.assertEqual(listado.status_code, 200)
        self.assertEqual(len(listado.data), 1)

    def test_detalle_inexistente(self):
        self.autenticar()
        self.assertEqual(self.client.get("/destinos/9999/").status_code, 404)

    def test_actualizar_y_desactivar(self):
        self.autenticar()
        creado = self.client.post("/destinos/", self.datos(), format="json")
        id = creado.data["destino_id"]
        datos = self.datos()
        datos["destino_pais"] = "Francia"
        actualizado = self.client.put(f"/destinos/{id}/", datos, format="json")
        self.assertEqual(actualizado.status_code, 200, actualizado.data)
        self.assertEqual(self.client.delete(f"/destinos/{id}/").status_code, 204)
        self.assertEqual(self.client.get(f"/destinos/{id}/").data["destino_estado"], "0")
