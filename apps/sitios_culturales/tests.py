from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.sitios_culturales.service.sitios_culturales_service import SitiosCulturalesService
from apps.destinos.models import Destino


class SitiosCulturalesServiceTests(TestCase):

    def setUp(self):
        self.service = SitiosCulturalesService()
        self.destino = Destino.objects.create(destino_nombre="Cartagena", destino_pais="Colombia")

    def datos(self, extra=None):
        datos = {
            "sitio_nombre": "Castillo San Felipe",
            "sitio_tipo": "Fortaleza",
            "sitio_direccion": "Av. Pedro de Heredia",
        }
        datos["destino"] = self.destino
        datos.update(extra or {})
        return datos

    def test_crear_asigna_estado_activo(self):
        obj = self.service.create_sitio(**self.datos())
        self.assertEqual(obj.sitio_estado, "1")
        self.assertIsNotNone(self.service.get_sitio_id(obj.pk))

    def test_actualizar(self):
        obj = self.service.create_sitio(**self.datos())
        datos = self.datos({"sitio_tipo": "Museo"})
        actualizado = self.service.update_sitio(obj.pk, **datos)
        self.assertEqual(actualizado.sitio_tipo, "Museo")

    def test_desactivar_y_no_permitir_actualizar(self):
        obj = self.service.create_sitio(**self.datos())
        self.assertTrue(self.service.deactivate_sitio(obj.pk))
        self.assertEqual(self.service.get_sitio_id(obj.pk).sitio_estado, "0")
        with self.assertRaises(ValueError):
            self.service.update_sitio(obj.pk, **self.datos())

    def test_desactivar_inexistente(self):
        self.assertFalse(self.service.deactivate_sitio(9999))


class SitiosCulturalesApiTests(TestCase):

    def setUp(self):
        self.client = APIClient()
        get_user_model().objects.create_user(username="tester", password="clave-de-prueba-123")
        self.destino = Destino.objects.create(destino_nombre="Cartagena", destino_pais="Colombia")

    def autenticar(self):
        respuesta = self.client.post(
            "/api/token/", {"username": "tester", "password": "clave-de-prueba-123"}, format="json"
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {respuesta.data['access']}")

    def datos(self):
        datos = {
            "sitio_nombre": "Castillo San Felipe",
            "sitio_tipo": "Fortaleza",
            "sitio_direccion": "Av. Pedro de Heredia",
        }
        datos["destino"] = self.destino.pk
        return datos

    def test_requiere_autenticacion(self):
        self.assertEqual(self.client.get("/sitios_culturales/").status_code, 401)

    def test_crear_y_listar(self):
        self.autenticar()
        creado = self.client.post("/sitios_culturales/", self.datos(), format="json")
        self.assertEqual(creado.status_code, 201, creado.data)
        listado = self.client.get("/sitios_culturales/")
        self.assertEqual(listado.status_code, 200)
        self.assertEqual(len(listado.data), 1)

    def test_detalle_inexistente(self):
        self.autenticar()
        self.assertEqual(self.client.get("/sitios_culturales/9999/").status_code, 404)

    def test_actualizar_y_desactivar(self):
        self.autenticar()
        creado = self.client.post("/sitios_culturales/", self.datos(), format="json")
        id = creado.data["sitio_id"]
        datos = self.datos()
        datos["sitio_tipo"] = "Museo"
        actualizado = self.client.put(f"/sitios_culturales/{id}/", datos, format="json")
        self.assertEqual(actualizado.status_code, 200, actualizado.data)
        self.assertEqual(self.client.delete(f"/sitios_culturales/{id}/").status_code, 204)
        self.assertEqual(self.client.get(f"/sitios_culturales/{id}/").data["sitio_estado"], "0")
