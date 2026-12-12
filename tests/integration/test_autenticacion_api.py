"""
Prueba de integración de la autenticación: registro, login con JWT y perfil.
"""

from rest_framework.test import APIClient

from tests.integration.base import ApiTestCase


class AutenticacionApiTests(ApiTestCase):
    """
    Esta clase sirve para probar el recorrido completo de una persona:
    registrarse, iniciar sesión y consultar su perfil.
    """

    def test_registro_login_y_perfil(self):
        """
        Este método sirve para comprobar el registro con validaciones, el login
        con credenciales correctas e incorrectas, y el acceso protegido al perfil.
        """
        # Datos de un registro válido
        datos = {
            "usuario": "ana_01",
            "correo": "ana@example.com",
            "password": "clave12345",
            "nombre": "Ana Pérez",
            "celular": "3001234567",
        }
        # El registro es público y responde 201 sin devolver la contraseña
        registro = self.cliente.post("/usuarios/registro/", datos, format="json")
        self.assertEqual(registro.status_code, 201, registro.data)
        self.assertNotIn("password", registro.data)
        # Repetir el mismo registro es un error de negocio (usuario y correo ya existen)
        repetido = self.cliente.post("/usuarios/registro/", datos, format="json")
        self.assertEqual(repetido.status_code, 400)
        # Un registro con usuario y contraseña mal formados falla por las expresiones regulares
        invalido = self.cliente.post(
            "/usuarios/registro/",
            {"usuario": "a!", "correo": "otro@example.com", "password": "corta"},
            format="json",
        )
        self.assertEqual(invalido.status_code, 400)
        self.assertIn("usuario", invalido.data)
        self.assertIn("password", invalido.data)
        # Un login con la contraseña equivocada responde 401
        malo = self.cliente.post(
            "/usuarios/login/", {"usuario": "ana_01", "password": "incorrecta1"}, format="json"
        )
        self.assertEqual(malo.status_code, 401)
        # Un login correcto devuelve los dos tokens y los datos del usuario
        login = self.cliente.post(
            "/usuarios/login/", {"usuario": "ana_01", "password": "clave12345"}, format="json"
        )
        self.assertEqual(login.status_code, 200)
        self.assertIn("access", login.data)
        self.assertIn("refresh", login.data)
        self.assertEqual(login.data["usuario"]["usuario"], "ana_01")
        # Sin token, el perfil está protegido
        self.assertEqual(self.cliente.get("/usuarios/perfil/").status_code, 401)
        # Con el token de acceso se puede consultar el perfil
        autenticado = APIClient()
        autenticado.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        perfil = autenticado.get("/usuarios/perfil/")
        self.assertEqual(perfil.status_code, 200)
        self.assertEqual(perfil.data["correo"], "ana@example.com")
        # También se puede cambiar el nombre con una actualización parcial
        cambio = autenticado.patch("/usuarios/perfil/", {"nombre": "Ana María"}, format="json")
        self.assertEqual(cambio.status_code, 200)
        self.assertEqual(cambio.data["nombre"], "Ana María")

    def test_registro_y_login_ignoran_un_token_viejo(self):
        """
        Este método sirve para comprobar que un token vencido o inválido guardado
        en el navegador no impide registrarse ni iniciar sesión.
        """
        # Cliente que manda un token inválido, como un navegador con sesión vieja
        viejo = APIClient()
        viejo.credentials(HTTP_AUTHORIZATION="Bearer token.viejo.invalido")
        datos = {
            "usuario": "tin_01",
            "correo": "tin@example.com",
            "password": "clave12345",
            "nombre": "Tin Anton",
            "celular": "3001234567",
        }
        # El registro responde 201 aunque el token sea inválido
        self.assertEqual(viejo.post("/usuarios/registro/", datos, format="json").status_code, 201)
        # El login también responde 200 con el mismo token inválido
        login = viejo.post("/usuarios/login/", {"usuario": "tin_01", "password": "clave12345"}, format="json")
        self.assertEqual(login.status_code, 200, login.data)
