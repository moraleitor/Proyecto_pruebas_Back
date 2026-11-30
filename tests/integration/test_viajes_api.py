"""
Prueba de integración del CRUD de viajes por HTTP.
"""

from apps.viajes.models import Viaje
from tests.integration.base import ApiTestCase


class ViajesApiTests(ApiTestCase):
    """
    Esta clase sirve para probar el CRUD completo de viajes de punta a punta.
    """

    def test_crud_completo_de_viajes(self):
        """
        Este método sirve para comprobar crear, listar, consultar, reemplazar,
        actualizar parcialmente y eliminar (de forma lógica) un viaje.
        """
        # Cliente ya autenticado
        cliente = self.cliente_de()
        # Crear: el viaje nuevo siempre inicia en estado planeado
        viaje = self.crear_viaje_api(cliente)
        self.assertEqual(viaje["estado"], "planeado")
        id_viaje = viaje["id_viaje"]
        # Crear con fechas invertidas debe fallar por una regla de negocio
        invertidas = cliente.post(
            "/viajes/",
            {"nombre": "Viaje malo", "fecha_inicio": "2026-12-20", "fecha_fin": "2026-12-10"},
            format="json",
        )
        self.assertEqual(invertidas.status_code, 400)
        # Crear con un nombre con símbolos peligrosos debe fallar por la regex
        con_simbolos = cliente.post(
            "/viajes/",
            {"nombre": "<script>", "fecha_inicio": "2026-12-10", "fecha_fin": "2026-12-20"},
            format="json",
        )
        self.assertEqual(con_simbolos.status_code, 400)
        # Crear con un estado distinto de planeado también falla
        con_estado = cliente.post(
            "/viajes/",
            {"nombre": "Viaje", "fecha_inicio": "2026-12-10", "fecha_fin": "2026-12-20", "estado": "en_curso"},
            format="json",
        )
        self.assertEqual(con_estado.status_code, 400)
        # Listar: aparece el viaje creado
        lista = cliente.get("/viajes/")
        self.assertEqual(lista.status_code, 200)
        self.assertEqual(len(lista.data), 1)
        # Consultar el detalle por id
        detalle = cliente.get(f"/viajes/{id_viaje}/")
        self.assertEqual(detalle.status_code, 200)
        self.assertEqual(detalle.data["nombre"], "Viaje a Cartagena")
        # Reemplazar (PUT) con todos los campos obligatorios
        reemplazo = cliente.put(
            f"/viajes/{id_viaje}/",
            {"nombre": "Viaje a Santa Marta", "fecha_inicio": "2026-12-11", "fecha_fin": "2026-12-21"},
            format="json",
        )
        self.assertEqual(reemplazo.status_code, 200, reemplazo.data)
        self.assertEqual(reemplazo.data["nombre"], "Viaje a Santa Marta")
        # Actualizar parcialmente (PATCH): avanzar el estado a en curso
        parcial = cliente.patch(f"/viajes/{id_viaje}/", {"estado": "en_curso"}, format="json")
        self.assertEqual(parcial.status_code, 200)
        self.assertEqual(parcial.data["estado"], "en_curso")
        # Volver a planeado no está permitido
        regreso = cliente.patch(f"/viajes/{id_viaje}/", {"estado": "planeado"}, format="json")
        self.assertEqual(regreso.status_code, 400)
        # Eliminar: responde 204 y el viaje deja de aparecer
        self.assertEqual(cliente.delete(f"/viajes/{id_viaje}/").status_code, 204)
        self.assertEqual(cliente.get(f"/viajes/{id_viaje}/").status_code, 404)
        self.assertEqual(len(cliente.get("/viajes/").data), 0)
        # Pero el registro sigue en la base de datos, marcado como inactivo (borrado lógico)
        self.assertFalse(Viaje.objects.get(pk=id_viaje).activo)
