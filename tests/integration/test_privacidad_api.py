"""
Prueba de integración de la privacidad: cada usuario solo ve y modifica lo suyo.
"""

from tests.integration.base import ApiTestCase


class PrivacidadApiTests(ApiTestCase):
    """
    Esta clase sirve para comprobar que un usuario no pueda acceder a los
    datos de otro, que es uno de los criterios de aprobación del proyecto.
    """

    def test_un_usuario_no_ve_ni_modifica_datos_de_otro(self):
        """
        Este método sirve para comprobar que Beto no pueda leer, cambiar, borrar
        ni usar el viaje de Ana, y que sin token nadie entre.
        """
        # Ana y Beto inician sesión
        ana = self.cliente_de("ana_01")
        beto = self.cliente_de("beto_01")
        # Ana crea un viaje
        id_viaje = self.crear_viaje_api(ana)["id_viaje"]
        # Sin token ninguna ruta protegida responde 401
        self.assertEqual(self.cliente.get("/viajes/").status_code, 401)
        # Beto no ve el viaje de Ana en su listado
        self.assertEqual(beto.get("/viajes/").data, [])
        # Beto no puede consultar el viaje de Ana por id
        self.assertEqual(beto.get(f"/viajes/{id_viaje}/").status_code, 404)
        # Beto no puede modificar el viaje de Ana
        self.assertEqual(beto.patch(f"/viajes/{id_viaje}/", {"nombre": "Robado"}, format="json").status_code, 404)
        # Beto no puede eliminar el viaje de Ana
        self.assertEqual(beto.delete(f"/viajes/{id_viaje}/").status_code, 404)
        # Beto no puede crear una actividad dentro del viaje de Ana
        intento = beto.post(
            "/actividades/",
            {"viaje": id_viaje, "nombre": "Tour guiado", "fecha": "2026-12-12", "hora": "09:00:00"},
            format="json",
        )
        self.assertEqual(intento.status_code, 400)
        # Beto no puede ver el resumen de presupuesto del viaje de Ana
        self.assertEqual(beto.get(f"/gastos/resumen/{id_viaje}/").status_code, 404)
        # El viaje de Ana sigue intacto
        detalle = ana.get(f"/viajes/{id_viaje}/")
        self.assertEqual(detalle.status_code, 200)
        self.assertEqual(detalle.data["nombre"], "Viaje a Cartagena")

    def test_usuario_no_puede_consultar_actividad_ajena(self):
        
        #Comprueba que una actividad solamente pueda
        #ser consultada por el propietario del viaje.

        ana = self.cliente_de("ana_01")
        beto = self.cliente_de("beto_01")

        id_viaje = self.crear_viaje_api(ana)["id_viaje"]

        actividad = ana.post(
            "/actividades/",
            {
                "viaje": id_viaje,
                "nombre": "Tour guiado",
                "fecha": "2026-12-12",
                "hora": "09:00:00",
            },
            format="json",
        )

        self.assertEqual(
            actividad.status_code, 201, actividad.data
        )

        id_actividad = actividad.data["id_actividad"]

        respuesta = beto.get(
            f"/actividades/{id_actividad}/"
        )

        self.assertEqual(
            respuesta.status_code, 404, respuesta.data
        )

        # La propietaria debe conservar el acceso.
        detalle = ana.get(
            f"/actividades/{id_actividad}/"
        )

        self.assertEqual(detalle.status_code, 200)


    def test_usuario_no_puede_modificar_actividad_ajena(self):
        
        #Comprueba que otro usuario no pueda modificar
        #una actividad que no le pertenece.

        ana = self.cliente_de("ana_01")
        beto = self.cliente_de("beto_01")

        id_viaje = self.crear_viaje_api(ana)["id_viaje"]

        actividad = ana.post(
            "/actividades/",
            {
                "viaje": id_viaje,
                "nombre": "Tour guiado",
                "fecha": "2026-12-12",
                "hora": "09:00:00",
            },
            format="json",
        )

        self.assertEqual(
            actividad.status_code, 201, actividad.data
        )

        id_actividad = actividad.data["id_actividad"]

        intento = beto.patch(
            f"/actividades/{id_actividad}/",
            {"nombre": "Actividad modificada"},
            format="json",
        )

        self.assertEqual(
            intento.status_code, 404, intento.data
        )

        # Comprobar que la información sigue intacta.
        detalle = ana.get(
            f"/actividades/{id_actividad}/"
        )

        self.assertEqual(detalle.status_code, 200)
        self.assertEqual(
            detalle.data["nombre"], "Tour guiado"
        )


    def test_usuario_no_puede_eliminar_actividad_ajena(self):
        
        #Comprueba que otro usuario no pueda eliminar
        #las actividades del propietario del viaje.

        ana = self.cliente_de("ana_01")
        beto = self.cliente_de("beto_01")

        id_viaje = self.crear_viaje_api(ana)["id_viaje"]

        actividad = ana.post(
            "/actividades/",
            {
                "viaje": id_viaje,
                "nombre": "Tour guiado",
                "fecha": "2026-12-12",
                "hora": "09:00:00",
            },
            format="json",
        )

        self.assertEqual(
            actividad.status_code, 201, actividad.data
        )

        id_actividad = actividad.data["id_actividad"]

        intento = beto.delete(
            f"/actividades/{id_actividad}/"
        )

        self.assertEqual(intento.status_code, 404)

        # La actividad debe continuar disponible.
        detalle = ana.get(
            f"/actividades/{id_actividad}/"
        )

        self.assertEqual(detalle.status_code, 200)
