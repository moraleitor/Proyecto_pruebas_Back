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


    def test_no_mover_actividad_a_viaje_ajeno(self):
        
        #Comprueba que una actividad no pueda trasladarse
        #a un viaje perteneciente a otro usuario.

        ana = self.cliente_de("ana_01")
        beto = self.cliente_de("beto_01")

        viaje_ana = self.crear_viaje_api(ana)["id_viaje"]
        viaje_beto = self.crear_viaje_api(beto)["id_viaje"]

        actividad = ana.post(
            "/actividades/",
            {
                "viaje": viaje_ana,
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

        intento = ana.patch(
            f"/actividades/{id_actividad}/",
            {"viaje": viaje_beto},
            format="json",
        )

        self.assertEqual(
            intento.status_code, 400, intento.data
        )

        detalle = ana.get(
            f"/actividades/{id_actividad}/"
        )

        self.assertEqual(detalle.status_code, 200)

        self.assertEqual(
            detalle.data["viaje"], viaje_ana
        )


    def test_no_mover_actividad_a_otro_viaje_propio(self):
        
        #Comprueba que una actividad no pueda cambiar de viaje, aunque ambos viajes pertenezcan
        #al mismo usuario.

        ana = self.cliente_de("ana_01")

        # Ana crea dos viajes propios.
        viaje_original = self.crear_viaje_api(ana)["id_viaje"]
        segundo_viaje = self.crear_viaje_api(ana)["id_viaje"]

        # Se comprueba que sean viajes diferentes.
        self.assertNotEqual(viaje_original, segundo_viaje)

        # Se crea una actividad en el primer viaje.
        actividad = ana.post(
            "/actividades/",
            {
                "viaje": viaje_original,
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

        # Se intenta trasladar al segundo viaje.
        intento = ana.patch(
            f"/actividades/{id_actividad}/",
            {"viaje": segundo_viaje},
            format="json",
        )

        # El sistema debe rechazar el traslado.
        self.assertEqual(
            intento.status_code, 400, intento.data
        )

        # Se consulta nuevamente la actividad.
        detalle = ana.get(
            f"/actividades/{id_actividad}/"
        )

        self.assertEqual(detalle.status_code, 200)

        # La actividad debe conservar su viaje original.
        self.assertEqual(
            detalle.data["viaje"], viaje_original
        )


    def test_no_filtrar_actividades_de_viaje_ajeno(self):
        
        #Comprueba que un usuario no pueda obtener
        #actividades de otro usuario mediante filtros.

        ana = self.cliente_de("ana_01")
        beto = self.cliente_de("beto_01")

        # Cada usuario crea su propio viaje.
        viaje_ana = self.crear_viaje_api(ana)["id_viaje"]
        viaje_beto = self.crear_viaje_api(beto)["id_viaje"]

        # Ana registra una actividad.
        actividad_ana = ana.post(
            "/actividades/",
            {
                "viaje": viaje_ana,
                "nombre": "Tour guiado",
                "fecha": "2026-12-12",
                "hora": "09:00:00",
            },
            format="json",
        )

        self.assertEqual(
            actividad_ana.status_code,
            201,
            actividad_ana.data
        )

        # Beto registra su propia actividad.
        actividad_beto = beto.post(
            "/actividades/",
            {
                "viaje": viaje_beto,
                "nombre": "Visita cultural",
                "fecha": "2026-12-12",
                "hora": "10:00:00",
            },
            format="json",
        )

        self.assertEqual(
            actividad_beto.status_code,
            201,
            actividad_beto.data
        )

        # Beto intenta filtrar por el viaje de Ana.
        intento = beto.get(
            f"/actividades/?viaje={viaje_ana}"
        )

        self.assertEqual(
            intento.status_code, 200, intento.data
        )

        # No debe recibir actividades ajenas.
        self.assertEqual(intento.data, [])

        # Beto sí puede consultar sus actividades.
        propias = beto.get(
            f"/actividades/?viaje={viaje_beto}"
        )

        self.assertEqual(propias.status_code, 200)
        self.assertEqual(len(propias.data), 1)

        self.assertEqual(
            propias.data[0]["id_actividad"],
            actividad_beto.data["id_actividad"]
        )

        # Ana conserva el acceso a su actividad.
        originales = ana.get(
            f"/actividades/?viaje={viaje_ana}"
        )

        self.assertEqual(originales.status_code, 200)
        self.assertEqual(len(originales.data), 1)

        self.assertEqual(
            originales.data[0]["id_actividad"],
            actividad_ana.data["id_actividad"]
        )


    def test_usuario_no_puede_reemplazar_viaje_ajeno(self):
        
        #Comprueba que un usuario no pueda reemplazar
        #mediante PUT un viaje que pertenece a otra persona.+

        # Se crean dos usuarios autenticados.
        ana = self.cliente_de("ana_01")
        beto = self.cliente_de("beto_01")

        # Ana crea su propio viaje.
        id_viaje = self.crear_viaje_api(ana)["id_viaje"]

        # Se consultan los datos originales.
        original = ana.get(f"/viajes/{id_viaje}/")

        self.assertEqual(
            original.status_code, 200, original.data
        )

        # Se guardan los datos editables del viaje.
        datos = {
            "nombre": "Viaje modificado",
            "fecha_inicio": original.data["fecha_inicio"],
            "fecha_fin": original.data["fecha_fin"],
            "presupuesto": original.data["presupuesto"],
            "estado": original.data["estado"],
        }

        # Beto intenta reemplazar el viaje de Ana.
        intento = beto.put(
            f"/viajes/{id_viaje}/",
            datos,
            format="json",
        )

        # El sistema debe rechazar la operación.
        self.assertEqual(
            intento.status_code, 404, intento.data
        )

        # Ana consulta nuevamente su viaje.
        detalle = ana.get(f"/viajes/{id_viaje}/")

        self.assertEqual(detalle.status_code, 200)

        # Los datos originales deben permanecer intactos.
        self.assertEqual(detalle.data, original.data)


    def test_actividades_ocultas_en_viaje_desactivado(self):
        
        #Comprueba que las actividades de un viaje
        #desactivado no puedan consultarse mediante la API.

        # Ana inicia sesión.
        ana = self.cliente_de("ana_01")

        # Se crea un viaje propio.
        id_viaje = self.crear_viaje_api(ana)["id_viaje"]

        # Se registra una actividad dentro del viaje.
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

        # Antes de desactivar el viaje,
        # la actividad debe estar disponible.
        detalle_inicial = ana.get(
            f"/actividades/{id_actividad}/"
        )

        self.assertEqual(
            detalle_inicial.status_code, 200
        )

        # Se desactiva el viaje mediante borrado lógico.
        baja = ana.delete(f"/viajes/{id_viaje}/")

        self.assertEqual(baja.status_code, 204)

        # El viaje ya no debe estar disponible.
        viaje_inactivo = ana.get(f"/viajes/{id_viaje}/")

        self.assertEqual(
            viaje_inactivo.status_code, 404
        )

        # La actividad tampoco debe estar disponible.
        detalle_final = ana.get(
            f"/actividades/{id_actividad}/"
        )

        self.assertEqual(
            detalle_final.status_code, 404
        )

        # El listado filtrado debe estar vacío.
        listado = ana.get(
            f"/actividades/?viaje={id_viaje}"
        )

        self.assertEqual(listado.status_code, 200)
        self.assertEqual(listado.data, [])
