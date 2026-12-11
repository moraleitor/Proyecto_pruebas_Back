"""
Prueba de integración de los módulos de un viaje: destinos, sitios culturales,
actividades y notas.
"""

from tests.integration.base import ApiTestCase


class ModulosApiTests(ApiTestCase):
    """
    Esta clase sirve para probar que los módulos dependientes de un viaje
    se creen, se relacionen entre sí y respeten sus validaciones.
    """

    def test_destinos_sitios_actividades_y_notas(self):
        """
        Este método sirve para comprobar el recorrido: un destino con su sitio
        cultural, una actividad dentro de las fechas y un pendiente que se completa.
        """
        # Ana inicia sesión y crea un viaje
        ana = self.cliente_de("ana_01")
        id_viaje = self.crear_viaje_api(ana)["id_viaje"]

        # ---- Destinos ----
        # Crear un destino con coordenadas válidas
        destino = ana.post(
            "/destinos/",
            {"viaje": id_viaje, "nombre": "Centro Histórico", "latitud": "10.423000", "longitud": "-75.551000"},
            format="json",
        )
        self.assertEqual(destino.status_code, 201, destino.data)
        id_destino = destino.data["id_destino"]
        # Una latitud fuera de rango (mayor a 90) se rechaza
        fuera = ana.post(
            "/destinos/", {"viaje": id_viaje, "nombre": "Lugar raro", "latitud": "95.0"}, format="json"
        )
        self.assertEqual(fuera.status_code, 400)
        # El listado se puede filtrar por viaje
        self.assertEqual(len(ana.get(f"/destinos/?viaje={id_viaje}").data), 1)
        # Un filtro que no es un número entero se rechaza
        self.assertEqual(ana.get("/destinos/?viaje=abc").status_code, 400)

        # ---- Sitios culturales ----
        # Crear un sitio de tipo patrimonio dentro del destino
        sitio = ana.post(
            "/sitios_culturales/",
            {"destino": id_destino, "nombre": "Castillo San Felipe", "tipo": "patrimonio", "descripcion": "Fortaleza"},
            format="json",
        )
        self.assertEqual(sitio.status_code, 201, sitio.data)
        # El sitio también informa el viaje de su destino (el frontend lo usa para filtrar)
        self.assertIn("viaje", sitio.data)
        # Un tipo que no está entre los cuatro permitidos se rechaza
        tipo_malo = ana.post(
            "/sitios_culturales/",
            {"destino": id_destino, "nombre": "Museo", "tipo": "museo"},
            format="json",
        )
        self.assertEqual(tipo_malo.status_code, 400)
        # El listado se puede filtrar por destino
        self.assertEqual(len(ana.get(f"/sitios_culturales/?destino={id_destino}").data), 1)

        # ---- Actividades ----
        # Crear una actividad dentro de las fechas del viaje
        actividad = ana.post(
            "/actividades/",
            {"viaje": id_viaje, "nombre": "Tour guiado", "fecha": "2026-12-12", "hora": "09:00:00"},
            format="json",
        )
        self.assertEqual(actividad.status_code, 201, actividad.data)
        # Una actividad fuera de las fechas del viaje se rechaza
        tarde = ana.post(
            "/actividades/",
            {"viaje": id_viaje, "nombre": "Muy tarde", "fecha": "2027-01-05", "hora": "09:00:00"},
            format="json",
        )
        self.assertEqual(tarde.status_code, 400)

        # ---- Notas y pendientes ----
        # Crear un pendiente
        nota = ana.post(
            "/notas/",
            {"viaje": id_viaje, "contenido": "Llevar pasaporte", "es_pendiente": True},
            format="json",
        )
        self.assertEqual(nota.status_code, 201, nota.data)
        # Marcar el pendiente como completado
        completada = ana.patch(f"/notas/{nota.data['id_nota']}/", {"completada": True}, format="json")
        self.assertEqual(completada.status_code, 200)
        self.assertTrue(completada.data["completada"])
        # Una nota normal (no pendiente) no se puede crear ya completada
        absurda = ana.post(
            "/notas/",
            {"viaje": id_viaje, "contenido": "Nota normal", "es_pendiente": False, "completada": True},
            format="json",
        )
        self.assertEqual(absurda.status_code, 400)

        # ---- Borrado lógico en cascada de visibilidad ----
        # Al eliminar el destino, su sitio cultural deja de aparecer
        self.assertEqual(ana.delete(f"/destinos/{id_destino}/").status_code, 204)
        self.assertEqual(ana.get("/sitios_culturales/").data, [])
