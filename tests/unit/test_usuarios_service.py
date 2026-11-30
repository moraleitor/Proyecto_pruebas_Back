"""
Pruebas unitarias del servicio de usuarios (registro).
"""

from django.test import TestCase  # clase de pruebas con base de datos temporal

from apps.service.usuarios_service.usuarios_service import UsuariosService


class UsuariosServiceTests(TestCase):
    """
    Esta clase sirve para probar las reglas del registro de usuarios.
    """

    def setUp(self):
        """
        Este método sirve para crear el servicio antes de cada prueba.
        """
        # Servicio con su repositorio real
        self.servicio = UsuariosService()

    def test_registrar_guarda_la_contrasena_con_hash(self):
        """
        Este método sirve para comprobar que la contraseña no se guarde en
        texto plano sino como hash, pero que aun así se pueda verificar.
        """
        # Se registra una persona nueva
        usuario = self.servicio.registrar(
            usuario="ana_01", correo="ana@example.com", password="clave12345"
        )
        # Lo guardado no puede ser igual a la contraseña escrita
        self.assertNotEqual(usuario.password, "clave12345")
        # Pero la contraseña original sí debe validar contra el hash
        self.assertTrue(usuario.check_password("clave12345"))

    def test_registrar_rechaza_correo_repetido(self):
        """
        Este método sirve para comprobar que no se puedan crear dos cuentas
        con el mismo correo, aunque cambien las mayúsculas.
        """
        # Primera cuenta con el correo
        self.servicio.registrar(usuario="ana_01", correo="ana@example.com", password="clave12345")
        # Una segunda cuenta con el mismo correo en mayúsculas debe ser rechazada
        with self.assertRaises(ValueError):
            self.servicio.registrar(usuario="otra_01", correo="ANA@example.com", password="clave12345")
