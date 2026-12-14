"""
Prueba de integración del CRUD de viajes por HTTP.
"""

from datetime import date

from apps.models import Actividad, Viaje
from tests.integration.base import ApiTestCase


class ViajesApiTests(ApiTestCase):
    """
    Esta clase sirve para probar el CRUD completo de viajes de punta a punta.
    """

    def crear_actividad_api(
        self,
        cliente,
        id_viaje,
        fecha,
        nombre="Tour guiado"
    ):
        """
        Crea una actividad mediante la API REST.

        Este metodo auxiliar permite reutilizar la
        preparacion de actividades en las pruebas
        de integridad de fechas.
        """

        respuesta = cliente.post(
            "/actividades/",
            {
                "viaje": id_viaje,
                "nombre": nombre,
                "fecha": fecha,
                "hora": "09:00:00",
            },
            format="json"
        )

        # La actividad debe crearse correctamente
        # antes de continuar con la prueba.
        self.assertEqual(
            respuesta.status_code,
            201,
            respuesta.data
        )

        return respuesta.data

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

    def test_api_rechaza_fecha_fin_con_actividades_fuera(self):
        """
        Comprueba que la API rechace la reduccion
        de la fecha final de un viaje cuando deja
        actividades activas fuera del periodo.
        """

        cliente = self.cliente_de()

        viaje = self.crear_viaje_api(cliente)

        id_viaje = viaje["id_viaje"]

        actividad = self.crear_actividad_api(
            cliente,
            id_viaje,
            fecha="2026-12-18"
        )

        id_actividad = actividad["id_actividad"]

        # Se intenta reducir el periodo del viaje.
        respuesta = cliente.patch(
            f"/viajes/{id_viaje}/",
            {"fecha_fin": "2026-12-15"},
            format="json"
        )

        # La API debe rechazar la peticion.
        self.assertEqual(
            respuesta.status_code,
            400,
            respuesta.data
        )

        # Se comprueba el mensaje de negocio.
        self.assertEqual(
            respuesta.data["detail"],
            "No se pueden modificar las fechas del viaje "
            "porque existen actividades activas fuera del nuevo periodo."
        )

        # Se consulta nuevamente el viaje mediante HTTP.
        detalle = cliente.get(
            f"/viajes/{id_viaje}/"
        )

        self.assertEqual(detalle.status_code, 200)

        self.assertEqual(
            detalle.data["fecha_fin"],
            "2026-12-20"
        )

        # Se verifica la informacion almacenada.
        viaje_bd = Viaje.objects.get(pk=id_viaje)

        actividad_bd = Actividad.objects.get(
            pk=id_actividad
        )

        self.assertEqual(
            viaje_bd.fecha_fin,
            date(2026, 12, 20)
        )

        self.assertEqual(
            actividad_bd.fecha,
            date(2026, 12, 18)
        )

        self.assertEqual(
            actividad_bd.viaje_id,
            id_viaje
        )

        self.assertTrue(viaje_bd.activo)
        self.assertTrue(actividad_bd.activo)

    def test_api_rechaza_fecha_inicio_con_actividades_fuera(self):
        """
        Comprueba que la API rechace un cambio
        de fecha inicial que deje actividades
        activas fuera del nuevo periodo.
        """

        cliente = self.cliente_de()

        viaje = self.crear_viaje_api(cliente)

        id_viaje = viaje["id_viaje"]

        actividad = self.crear_actividad_api(
            cliente,
            id_viaje,
            fecha="2026-12-12"
        )

        id_actividad = actividad["id_actividad"]

        # La actividad quedaria antes del nuevo inicio.
        respuesta = cliente.patch(
            f"/viajes/{id_viaje}/",
            {"fecha_inicio": "2026-12-15"},
            format="json"
        )

        self.assertEqual(
            respuesta.status_code,
            400,
            respuesta.data
        )

        self.assertEqual(
            respuesta.data["detail"],
            "No se pueden modificar las fechas del viaje "
            "porque existen actividades activas fuera del nuevo periodo."
        )

        # Se verifica la respuesta HTTP posterior.
        detalle = cliente.get(
            f"/viajes/{id_viaje}/"
        )

        self.assertEqual(detalle.status_code, 200)

        self.assertEqual(
            detalle.data["fecha_inicio"],
            "2026-12-10"
        )

        self.assertEqual(
            detalle.data["fecha_fin"],
            "2026-12-20"
        )

        # Se comprueba la persistencia de los registros.
        viaje_bd = Viaje.objects.get(pk=id_viaje)

        actividad_bd = Actividad.objects.get(
            pk=id_actividad
        )

        self.assertEqual(
            viaje_bd.fecha_inicio,
            date(2026, 12, 10)
        )

        self.assertEqual(
            viaje_bd.fecha_fin,
            date(2026, 12, 20)
        )

        self.assertEqual(
            actividad_bd.fecha,
            date(2026, 12, 12)
        )

        self.assertEqual(
            actividad_bd.viaje_id,
            id_viaje
        )

        self.assertTrue(viaje_bd.activo)
        self.assertTrue(actividad_bd.activo)

    def test_api_permite_reducir_fechas_con_actividades_dentro(self):
        """
        Comprueba que la API permita reducir el
        periodo cuando las actividades permanecen
        dentro de las nuevas fechas del viaje.
        """

        cliente = self.cliente_de()

        viaje = self.crear_viaje_api(cliente)

        id_viaje = viaje["id_viaje"]

        primera = self.crear_actividad_api(
            cliente,
            id_viaje,
            fecha="2026-12-12",
            nombre="Tour de bienvenida"
        )

        ultima = self.crear_actividad_api(
            cliente,
            id_viaje,
            fecha="2026-12-18",
            nombre="Tour de despedida"
        )

        # Las nuevas fechas coinciden con las actividades.
        respuesta = cliente.patch(
            f"/viajes/{id_viaje}/",
            {
                "fecha_inicio": "2026-12-12",
                "fecha_fin": "2026-12-18",
            },
            format="json"
        )

        self.assertEqual(
            respuesta.status_code,
            200,
            respuesta.data
        )

        self.assertEqual(
            respuesta.data["fecha_inicio"],
            "2026-12-12"
        )

        self.assertEqual(
            respuesta.data["fecha_fin"],
            "2026-12-18"
        )

        # Se comprueba la informacion persistida.
        viaje_bd = Viaje.objects.get(pk=id_viaje)

        primera_bd = Actividad.objects.get(
            pk=primera["id_actividad"]
        )

        ultima_bd = Actividad.objects.get(
            pk=ultima["id_actividad"]
        )

        self.assertEqual(
            viaje_bd.fecha_inicio,
            date(2026, 12, 12)
        )

        self.assertEqual(
            viaje_bd.fecha_fin,
            date(2026, 12, 18)
        )

        self.assertEqual(
            primera_bd.fecha,
            viaje_bd.fecha_inicio
        )

        self.assertEqual(
            ultima_bd.fecha,
            viaje_bd.fecha_fin
        )

        self.assertEqual(
            primera_bd.viaje_id,
            id_viaje
        )

        self.assertEqual(
            ultima_bd.viaje_id,
            id_viaje
        )

        self.assertTrue(viaje_bd.activo)
        self.assertTrue(primera_bd.activo)
        self.assertTrue(ultima_bd.activo)

        # Ambas actividades permanecen visibles por HTTP.
        listado = cliente.get(
            f"/actividades/?viaje={id_viaje}"
        )

        self.assertEqual(listado.status_code, 200)

        self.assertEqual(len(listado.data), 2)

        self.assertEqual(
            {item["id_actividad"] for item in listado.data},
            {
                primera["id_actividad"],
                ultima["id_actividad"]
            }
        )

    def test_api_permite_cambiar_fechas_tras_desactivar_actividad(self):
        """
        Comprueba que la API permita cambiar las fechas
        despues de desactivar la actividad incompatible.
        """

        cliente = self.cliente_de()

        viaje = self.crear_viaje_api(cliente)

        id_viaje = viaje["id_viaje"]

        actividad = self.crear_actividad_api(
            cliente,
            id_viaje,
            fecha="2026-12-18"
        )

        id_actividad = actividad["id_actividad"]

        # Primer intento: la actividad esta activa
        # y debe impedir el cambio de fechas.
        intento = cliente.patch(
            f"/viajes/{id_viaje}/",
            {"fecha_fin": "2026-12-15"},
            format="json"
        )

        self.assertEqual(
            intento.status_code,
            400,
            intento.data
        )

        self.assertEqual(
            intento.data["detail"],
            "No se pueden modificar las fechas del viaje "
            "porque existen actividades activas fuera del nuevo periodo."
        )

        # Se desactiva la actividad mediante HTTP.
        eliminacion = cliente.delete(
            f"/actividades/{id_actividad}/"
        )

        self.assertEqual(
            eliminacion.status_code,
            204
        )

        # La actividad ya no debe estar disponible.
        detalle_actividad = cliente.get(
            f"/actividades/{id_actividad}/"
        )

        self.assertEqual(
            detalle_actividad.status_code,
            404
        )

        # Segundo intento: ahora debe permitirse.
        respuesta = cliente.patch(
            f"/viajes/{id_viaje}/",
            {"fecha_fin": "2026-12-15"},
            format="json"
        )

        self.assertEqual(
            respuesta.status_code,
            200,
            respuesta.data
        )

        self.assertEqual(
            respuesta.data["fecha_fin"],
            "2026-12-15"
        )

        # Se comprueba la informacion almacenada.
        viaje_bd = Viaje.objects.get(pk=id_viaje)

        actividad_bd = Actividad.objects.get(
            pk=id_actividad
        )

        self.assertEqual(
            viaje_bd.fecha_fin,
            date(2026, 12, 15)
        )

        self.assertEqual(
            actividad_bd.fecha,
            date(2026, 12, 18)
        )

        self.assertEqual(
            actividad_bd.viaje_id,
            id_viaje
        )

        self.assertTrue(viaje_bd.activo)

        # El registro historico se conserva inactivo.
        self.assertFalse(actividad_bd.activo)

        listado = cliente.get(
            f"/actividades/?viaje={id_viaje}"
        )

        self.assertEqual(listado.status_code, 200)

        self.assertEqual(listado.data, [])
