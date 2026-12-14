from tests.fabricas import CONTRASENA, crear_usuario
from tests.integration.base import ApiTestCase


class ContratoUsuariosTests(ApiTestCase):

    def test_registro_cumple_contrato(self):
        # Actuar: registrar una cuenta nueva (no necesita sesión)
        respuesta = self.cliente.post("/usuarios/registro/", {"usuario": "carla_01", "correo": "carla@example.com", "password": CONTRASENA}, format="json")

        # Verificar 1: 201 = creado
        self.assertEqual(respuesta.status_code, 201)
        datos = respuesta.json()

        # Verificar 2: campos exactos (la contraseña NUNCA debe venir)
        self.assertEqual(set(datos), {"id_usuario", "usuario", "correo", "nombre", "celular"})
        self.assertNotIn("password", datos)

        # Verificar 3: tipos
        self.assertIsInstance(datos["id_usuario"], int)
        self.assertIsInstance(datos["usuario"], str)
        self.assertIsInstance(datos["correo"], str)

    def test_login_cumple_contrato(self):
        # Preparar: crear la usuaria directamente en la base de datos
        crear_usuario("ana_01")

        # Actuar: iniciar sesión
        respuesta = self.cliente.post("/usuarios/login/", {"usuario": "ana_01", "password": CONTRASENA}, format="json")

        # Verificar: 200 y la respuesta trae los dos tokens y los datos del usuario
        self.assertEqual(respuesta.status_code, 200)
        datos = respuesta.json()
        self.assertEqual(set(datos), {"access", "refresh", "usuario"})
        self.assertIsInstance(datos["access"], str)
        self.assertIsInstance(datos["refresh"], str)
        # "usuario" es un objeto dentro de la respuesta, con sus propios campos
        self.assertEqual(set(datos["usuario"]), {"id_usuario", "usuario", "correo"})

    def test_login_incorrecto_devuelve_401(self):
        # Contraseña equivocada: 401 = no autorizado
        crear_usuario("ana_01")
        respuesta = self.cliente.post("/usuarios/login/", {"usuario": "ana_01", "password": "otraClave99"}, format="json")
        self.assertEqual(respuesta.status_code, 401)
        self.assertEqual(set(respuesta.json()), {"detail"})

    def test_perfil_sin_token_devuelve_401(self):
        # Sin iniciar sesión no se puede ver el perfil
        respuesta = self.cliente.get("/usuarios/perfil/")
        self.assertEqual(respuesta.status_code, 401)
        self.assertEqual(set(respuesta.json()), {"detail"})