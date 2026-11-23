from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.usuarios.service.usuarios_service import UsuariosService


class UsuariosServiceTests(TestCase):

    def setUp(self):
        self.service = UsuariosService()
        pass

    def datos(self, extra=None):
        datos = {
            "usuario_nombre": "Maria Gomez",
            "usuario_email": "maria@example.com",
            "usuario_telefono": "3001234567",
        }
        datos.update(extra or {})
        return datos

    def test_crear_asigna_estado_activo(self):
        obj = self.service.create_usuario(**self.datos())
        self.assertEqual(obj.usuario_estado, "1")
        self.assertIsNotNone(self.service.get_usuario_id(obj.pk))

    def test_rechaza_duplicado_de_email(self):
        self.service.create_usuario(**self.datos())
        with self.assertRaises(ValueError):
            self.service.create_usuario(**self.datos({"usuario_nombre": "Otra Persona"}))

    def test_actualizar(self):
        obj = self.service.create_usuario(**self.datos())
        datos = self.datos({"usuario_nombre": "Maria G. Actualizada"})
        actualizado = self.service.update_usuario(obj.pk, **datos)
        self.assertEqual(actualizado.usuario_nombre, "Maria G. Actualizada")

    def test_desactivar_y_no_permitir_actualizar(self):
        obj = self.service.create_usuario(**self.datos())
        self.assertTrue(self.service.deactivate_usuario(obj.pk))
        self.assertEqual(self.service.get_usuario_id(obj.pk).usuario_estado, "0")
        with self.assertRaises(ValueError):
            self.service.update_usuario(obj.pk, **self.datos())

    def test_desactivar_inexistente(self):
        self.assertFalse(self.service.deactivate_usuario(9999))


class UsuariosApiTests(TestCase):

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
            "usuario_nombre": "Maria Gomez",
            "usuario_email": "maria@example.com",
            "usuario_telefono": "3001234567",
        }
        return datos

    def test_requiere_autenticacion(self):
        self.assertEqual(self.client.get("/usuarios/").status_code, 401)

    def test_crear_y_listar(self):
        self.autenticar()
        creado = self.client.post("/usuarios/", self.datos(), format="json")
        self.assertEqual(creado.status_code, 201, creado.data)
        listado = self.client.get("/usuarios/")
        self.assertEqual(listado.status_code, 200)
        self.assertEqual(len(listado.data), 1)

    def test_detalle_inexistente(self):
        self.autenticar()
        self.assertEqual(self.client.get("/usuarios/9999/").status_code, 404)

    def test_actualizar_y_desactivar(self):
        self.autenticar()
        creado = self.client.post("/usuarios/", self.datos(), format="json")
        id = creado.data["usuario_id"]
        datos = self.datos()
        datos["usuario_nombre"] = "Maria G. Actualizada"
        actualizado = self.client.put(f"/usuarios/{id}/", datos, format="json")
        self.assertEqual(actualizado.status_code, 200, actualizado.data)
        self.assertEqual(self.client.delete(f"/usuarios/{id}/").status_code, 204)
        self.assertEqual(self.client.get(f"/usuarios/{id}/").data["usuario_estado"], "0")
