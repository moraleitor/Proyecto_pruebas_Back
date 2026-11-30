"""
Pruebas unitarias de las expresiones regulares (validadores).
No usan la base de datos: solo comprueban que cada patrón acepte lo correcto
y rechace lo incorrecto.
"""

from django.core.exceptions import ValidationError  # error que lanzan los validadores
from django.test import SimpleTestCase  # clase de pruebas que no necesita base de datos

from common.validadores import validar_celular, validar_contrasena, validar_usuario


class ValidadoresTests(SimpleTestCase):
    """
    Esta clase sirve para probar los validadores con expresiones regulares
    que usan los serializers del proyecto.
    """

    def test_usuario_acepta_validos_y_rechaza_invalidos(self):
        """
        Este método sirve para comprobar que el usuario acepte letras, números y
        guion bajo, y rechace símbolos o textos demasiado cortos.
        """
        # Un usuario correcto no debe lanzar ningún error
        validar_usuario("ana_01")
        # Un usuario con símbolos debe ser rechazado
        with self.assertRaises(ValidationError):
            validar_usuario("ana!")
        # Un usuario de menos de 4 caracteres debe ser rechazado
        with self.assertRaises(ValidationError):
            validar_usuario("abc")

    def test_contrasena_exige_letra_y_numero(self):
        """
        Este método sirve para comprobar que la contraseña tenga mínimo 8
        caracteres con al menos una letra y un número.
        """
        # Una contraseña con letras y números es válida
        validar_contrasena("clave12345")
        # Una contraseña solo con letras es rechazada
        with self.assertRaises(ValidationError):
            validar_contrasena("solo_letras")
        # Una contraseña demasiado corta es rechazada
        with self.assertRaises(ValidationError):
            validar_contrasena("a1")

    def test_celular_colombiano(self):
        """
        Este método sirve para comprobar que el celular tenga 10 dígitos y
        empiece por 3, con el prefijo +57 opcional.
        """
        # Celular sin prefijo
        validar_celular("3001234567")
        # Celular con prefijo internacional
        validar_celular("+573001234567")
        # Un número que no empieza por 3 es rechazado
        with self.assertRaises(ValidationError):
            validar_celular("2001234567")
        # Un número con menos dígitos es rechazado
        with self.assertRaises(ValidationError):
            validar_celular("300123")
