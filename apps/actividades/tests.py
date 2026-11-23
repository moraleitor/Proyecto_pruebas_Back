from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.actividades.service.actividades_service import ActividadesService
from apps.usuarios.models import Usuario
from apps.destinos.models import Destino
from apps.viajes.models import Viaje


class ActividadesServiceTests(TestCase):

    def setUp(self):
        self.service = ActividadesService()
        usuario = Usuario.objects.create(usuario_nombre="Ana", usuario_email="ana@example.com")
        destino = Destino.objects.create(destino_nombre="Santa Marta", destino_pais="Colombia")
        self.viaje = Viaje.objects.create(viaje_titulo="Viaje base", viaje_fecha_inicio=date(2026, 12, 10), viaje_fecha_fin=date(2026, 12, 20), usuario=usuario, destino=destino)

    def datos(self, extra=None):
        datos = {
            "actividad_nombre": "Tour por la ciudad",
            "actividad_descripcion": "Recorrido guiado",
            "actividad_fecha": date(2026, 12, 12),
        }
        datos["viaje"] = self.viaje
        datos.update(extra or {})
        return datos

    def test_crear_asigna_estado_activo(self):
        obj = self.service.create_actividad(**self.datos())
        self.assertEqual(obj.actividad_estado, "1")
        self.assertIsNotNone(self.service.get_actividad_id(obj.pk))

    def test_rechaza_fecha_fuera_del_viaje(self):
        with self.assertRaises(ValueError):
            self.service.create_actividad(**self.datos({"actividad_fecha": date(2027, 1, 5)}))

    def test_actualizar(self):
        obj = self.service.create_actividad(**self.datos())
        datos = self.datos({"actividad_nombre": "Tour actualizado"})
        actualizado = self.service.update_actividad(obj.pk, **datos)
        self.assertEqual(actualizado.actividad_nombre, "Tour actualizado")

    def test_desactivar_y_no_permitir_actualizar(self):
        obj = self.service.create_actividad(**self.datos())
        self.assertTrue(self.service.deactivate_actividad(obj.pk))
        self.assertEqual(self.service.get_actividad_id(obj.pk).actividad_estado, "0")
        with self.assertRaises(ValueError):
            self.service.update_actividad(obj.pk, **self.datos())

    def test_desactivar_inexistente(self):
        self.assertFalse(self.service.deactivate_actividad(9999))


class ActividadesApiTests(TestCase):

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
            "actividad_nombre": "Tour por la ciudad",
            "actividad_descripcion": "Recorrido guiado",
            "actividad_fecha": "2026-12-12",
        }
        datos["viaje"] = self.viaje.pk
        return datos

    def test_requiere_autenticacion(self):
        self.assertEqual(self.client.get("/actividades/").status_code, 401)

    def test_crear_y_listar(self):
        self.autenticar()
        creado = self.client.post("/actividades/", self.datos(), format="json")
        self.assertEqual(creado.status_code, 201, creado.data)
        listado = self.client.get("/actividades/")
        self.assertEqual(listado.status_code, 200)
        self.assertEqual(len(listado.data), 1)

    def test_detalle_inexistente(self):
        self.autenticar()
        self.assertEqual(self.client.get("/actividades/9999/").status_code, 404)

    def test_actualizar_y_desactivar(self):
        self.autenticar()
        creado = self.client.post("/actividades/", self.datos(), format="json")
        id = creado.data["actividad_id"]
        datos = self.datos()
        datos["actividad_nombre"] = "Tour actualizado"
        actualizado = self.client.put(f"/actividades/{id}/", datos, format="json")
        self.assertEqual(actualizado.status_code, 200, actualizado.data)
        self.assertEqual(self.client.delete(f"/actividades/{id}/").status_code, 204)
        self.assertEqual(self.client.get(f"/actividades/{id}/").data["actividad_estado"], "0")
