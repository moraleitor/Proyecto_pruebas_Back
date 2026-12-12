#test_autenticacion_api.py: Verificación de la comunicación entre las capas.

"""
Prueba de integración de la autenticación: registro, login con JWT y perfil.
"""

from rest_framework.test import APIClient

from tests.integration.base import ApiTestCase

from datetime import timedelta

from rest_framework_simplejwt.tokens import AccessToken

from apps.models.usuario_model import Usuario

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

    def test_login_rechaza_cuenta_desactivada(self):
        """
        Verifica que un usuario con la cuenta desactivada
        no pueda iniciar sesión nuevamente.
        """

        # Preparar los datos del usuario.
        datos = {
            "usuario": "gabi_test",
            "correo": "gabi@example.com",
            "password": "clave12345",
        }

        # Registrar la cuenta.
        registro = self.cliente.post(
            "/usuarios/registro/",
            datos,
            format="json"
        )

        self.assertEqual(registro.status_code, 201, registro.data)

        # Iniciar sesión con la cuenta activa.
        login = self.cliente.post(
            "/usuarios/login/",
            {
                "usuario": "gabi_test",
                "password": "clave12345"
            },
            format="json"
        )

        self.assertEqual(login.status_code, 200, login.data)

        # Crear un cliente autenticado.
        autenticado = APIClient()

        autenticado.credentials(
            HTTP_AUTHORIZATION=f"Bearer {login.data['access']}"
        )

        # Desactivar la cuenta.
        baja = autenticado.delete("/usuarios/perfil/")

        self.assertEqual(baja.status_code, 204)

        # Intentar iniciar sesión nuevamente.
        nuevo_login = self.cliente.post(
            "/usuarios/login/",
            {
                "usuario": "gabi_test",
                "password": "clave12345"
            },
            format="json"
        )

        # La cuenta desactivada debe ser rechazada.
        self.assertEqual(nuevo_login.status_code, 401)


    def test_token_rechazado_despues_de_desactivar_cuenta(self):
    
        #Verifica que un token obtenido antes de desactivar
        #la cuenta ya no permita acceder al perfil.

        # Preparar los datos del usuario.
        datos = {
            "usuario": "gabi_token",
            "correo": "token@example.com",
            "password": "clave12345",
        }

        # Registrar el usuario.
        registro = self.cliente.post(
            "/usuarios/registro/",
            datos,
            format="json"
        )

        self.assertEqual(registro.status_code, 201, registro.data)

        # Obtener los tokens JWT.
        login = self.cliente.post(
            "/usuarios/login/",
            {
                "usuario": "gabi_token",
                "password": "clave12345"
            },
            format="json"
        )

        self.assertEqual(login.status_code, 200, login.data)

        autenticado = APIClient()

        autenticado.credentials(
            HTTP_AUTHORIZATION=f"Bearer {login.data['access']}"
        )

        # Comprobar que el token funciona inicialmente.
        perfil = autenticado.get("/usuarios/perfil/")

        self.assertEqual(perfil.status_code, 200)

        # Desactivar la cuenta.
        baja = autenticado.delete("/usuarios/perfil/")

        self.assertEqual(baja.status_code, 204)

        # Intentar acceder utilizando el token anterior.
        perfil_inactivo = autenticado.get("/usuarios/perfil/")

        # Comprobar que el acceso ya no está permitido.
        self.assertEqual(perfil_inactivo.status_code, 401)


    def test_renovar_token_valido(self):
        
        #Comprueba que un refresh token válido permita
        #obtener un nuevo access token.

        registro = self.cliente.post(
            "/usuarios/registro/",
            {
                "usuario": "gabi_refresh",
                "correo": "refresh@example.com",
                "password": "clave12345"
            },
            format="json"
        )

        self.assertEqual(registro.status_code, 201, registro.data)

        login = self.cliente.post(
            "/usuarios/login/",
            {
                "usuario": "gabi_refresh",
                "password": "clave12345"
            },
            format="json"
        )

        self.assertEqual(login.status_code, 200, login.data)

        renovacion = self.cliente.post(
            "/usuarios/token/refresh/",
            {"refresh": login.data["refresh"]},
            format="json"
        )

        self.assertEqual(renovacion.status_code, 200)
        self.assertIn("access", renovacion.data)

        # Comprobar que el nuevo token realmente funciona.
        autenticado = APIClient()

        autenticado.credentials(
            HTTP_AUTHORIZATION=f"Bearer {renovacion.data['access']}"
        )

        perfil = autenticado.get("/usuarios/perfil/")

        self.assertEqual(perfil.status_code, 200)
        self.assertEqual(perfil.data["usuario"], "gabi_refresh")


    def test_rechaza_token_invalido(self):
        
        #Comprueba que un token inválido no permita
        #acceder a recursos protegidos.
        

        autenticado = APIClient()

        autenticado.credentials(
            HTTP_AUTHORIZATION="Bearer token_invalido"
        )

        respuesta = autenticado.get("/usuarios/perfil/")

        self.assertEqual(respuesta.status_code, 401)


    def test_rechaza_token_expirado(self):
        
        #Comprueba que un access token vencido
        #no permita consultar el perfil.

        usuario = Usuario.objects.create_user(
            usuario="gabi_expirado",
            correo="expirado@example.com",
            password="clave12345"
        )

        # Crear un token para el usuario.
        token = AccessToken.for_user(usuario)

        # Establecer una fecha de expiración anterior.
        token.set_exp(lifetime=timedelta(seconds=-60))

        autenticado = APIClient()

        autenticado.credentials(
            HTTP_AUTHORIZATION=f"Bearer {str(token)}"
        )

        respuesta = autenticado.get("/usuarios/perfil/")

        self.assertEqual(respuesta.status_code, 401)


    def test_rechaza_refresh_de_cuenta_desactivada(self):
        
        #Comprueba que una cuenta desactivada no pueda
        #renovar su token de acceso.

        registro = self.cliente.post(
            "/usuarios/registro/",
            {
                "usuario": "gabi_baja",
                "correo": "baja@example.com",
                "password": "clave12345"
            },
            format="json"
        )

        self.assertEqual(registro.status_code, 201, registro.data)

        login = self.cliente.post(
            "/usuarios/login/",
            {
                "usuario": "gabi_baja",
                "password": "clave12345"
            },
            format="json"
        )

        self.assertEqual(login.status_code, 200, login.data)

        autenticado = APIClient()

        autenticado.credentials(
            HTTP_AUTHORIZATION=f"Bearer {login.data['access']}"
        )

        baja = autenticado.delete("/usuarios/perfil/")

        self.assertEqual(baja.status_code, 204)

        renovacion = self.cliente.post(
            "/usuarios/token/refresh/",
            {"refresh": login.data["refresh"]},
            format="json"
        )

        self.assertEqual(
            renovacion.status_code,
            401,
            renovacion.data
        )
