from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.gastos.service.gastos_service import GastosService
from apps.usuarios.models import Usuario
from apps.destinos.models import Destino
from apps.viajes.models import Viaje


class GastosServiceTests(TestCase):

    def setUp(self):
        self.service = GastosService()
        usuario = Usuario.objects.create(usuario_nombre="Ana", usuario_email="ana@example.com")
        destino = Destino.objects.create(destino_nombre="Santa Marta", destino_pais="Colombia")
        self.viaje = Viaje.objects.create(viaje_titulo="Viaje base", viaje_fecha_inicio=date(2026, 12, 10), viaje_fecha_fin=date(2026, 12, 20), usuario=usuario, destino=destino)

    def datos(self, extra=None):
        datos = {
            "gasto_concepto": "Hotel",
            "gasto_monto": Decimal("350000.00"),
            "gasto_fecha": date(2026, 12, 10),
        }
        datos["viaje"] = self.viaje
        datos.update(extra or {})
        return datos

    def test_crear_asigna_estado_activo(self):
        obj = self.service.create_gasto(**self.datos())
        self.assertEqual(obj.gasto_estado, "1")
        self.assertIsNotNone(self.service.get_gasto_id(obj.pk))

    def test_rechaza_monto_cero(self):
        with self.assertRaises(ValueError):
            self.service.create_gasto(**self.datos({"gasto_monto": Decimal("0")}))

    def test_actualizar(self):
        obj = self.service.create_gasto(**self.datos())
        datos = self.datos({"gasto_concepto": "Hotel actualizado"})
        actualizado = self.service.update_gasto(obj.pk, **datos)
        self.assertEqual(actualizado.gasto_concepto, "Hotel actualizado")

    def test_desactivar_y_no_permitir_actualizar(self):
        obj = self.service.create_gasto(**self.datos())
        self.assertTrue(self.service.deactivate_gasto(obj.pk))
        self.assertEqual(self.service.get_gasto_id(obj.pk).gasto_estado, "0")
        with self.assertRaises(ValueError):
            self.service.update_gasto(obj.pk, **self.datos())

    def test_desactivar_inexistente(self):
        self.assertFalse(self.service.deactivate_gasto(9999))


class GastosApiTests(TestCase):

    def setUp(self):
        self.client = APIClient()
        get_user_model().objects.create_user(username="tester", password="clave-de-prueba-123")
        usuario = Usuario.objects.create(usuario_nombre="Ana", usuario_email="ana@example.com")
        destino = Destino.objects.create(destino_nombre="Santa Marta", destino_pais="Colombia")
        self.viaje = Viaje.objects.create(viaje_titulo="Viaje base", viaje_fecha_inicio=date(2026, 12, 10), viaje_fecha_fin=date(2026, 12, 20), usuario=usuario, destino=destino)

    def autenticar(self):
        respuesta = self.client.post(
            "/api/token/", {"username": "tester", "password": "clave-de-prueba-123"}, format="json"
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {respuesta.data['access']}")

    def datos(self):
        datos = {
            "gasto_concepto": "Hotel",
            "gasto_monto": "350000.00",
            "gasto_fecha": "2026-12-10",
        }
        datos["viaje"] = self.viaje.pk
        return datos

    def test_requiere_autenticacion(self):
        self.assertEqual(self.client.get("/gastos/").status_code, 401)

    def test_crear_y_listar(self):
        self.autenticar()
        creado = self.client.post("/gastos/", self.datos(), format="json")
        self.assertEqual(creado.status_code, 201, creado.data)
        listado = self.client.get("/gastos/")
        self.assertEqual(listado.status_code, 200)
        self.assertEqual(len(listado.data), 1)

    def test_detalle_inexistente(self):
        self.autenticar()
        self.assertEqual(self.client.get("/gastos/9999/").status_code, 404)

    def test_actualizar_y_desactivar(self):
        self.autenticar()
        creado = self.client.post("/gastos/", self.datos(), format="json")
        id = creado.data["gasto_id"]
        datos = self.datos()
        datos["gasto_concepto"] = "Hotel actualizado"
        actualizado = self.client.put(f"/gastos/{id}/", datos, format="json")
        self.assertEqual(actualizado.status_code, 200, actualizado.data)
        self.assertEqual(self.client.delete(f"/gastos/{id}/").status_code, 204)
        self.assertEqual(self.client.get(f"/gastos/{id}/").data["gasto_estado"], "0")
