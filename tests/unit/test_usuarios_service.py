#test_usuarios_service.py:  Verificación de las reglas de negocio.

"""
Pruebas unitarias del servicio de usuarios (registro).
"""

from django.test import TestCase  # clase de pruebas con base de datos temporal

from apps.models.usuario_model import Usuario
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

    def test_rechaza_usuario_repetido(self):
        """
        Comprueba que no se permita registrar un nombre
        de usuario repetido y que no se cree otra cuenta.
        """

        self.servicio.registrar(
            usuario="ana_01",
            correo="ana@example.com",
            password="clave12345"
        )

        with self.assertRaises(ValueError):
            self.servicio.registrar(
                usuario="ANA_01",
                correo="otra@example.com",
                password="clave12345"
            )

        # Esta comprobación debe estar fuera del assertRaises.
        self.assertEqual(Usuario.objects.count(), 1)

    def test_rechaza_correo_ajeno_en_perfil(self):
            ana = self.servicio.registrar(usuario="ana_01",
        correo="ana@example.com", password="clave12345")
            self.servicio.registrar(usuario="beto_01",
        correo="beto@example.com", password="clave12345")
            with self.assertRaises(ValueError):
                 self.servicio.actualizar_perfil(ana, correo="BETO@example.com")
            ana.refresh_from_db()
            self.assertEqual(ana.correo, "ana@example.com")