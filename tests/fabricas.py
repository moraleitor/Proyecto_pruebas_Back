"""
Funciones auxiliares para las pruebas.

Sirven para crear rápidamente usuarios y viajes de ejemplo y así no repetir
el mismo código al inicio de cada prueba.
"""

from datetime import date  # fechas de ejemplo
from decimal import Decimal  # dinero con precisión exacta

from apps.usuarios.models import Usuario
from apps.viajes.models import Viaje

# Contraseña que usan todos los usuarios de prueba (cumple la regex: letras y números)
CONTRASENA = "clave12345"


def crear_usuario(usuario="ana_01", correo=None):
    """
    Esta función sirve para crear un usuario de prueba directamente en la base de datos.
    Si no se indica un correo, se arma uno a partir del nombre de usuario.
    """
    # create_user guarda la contraseña como hash, igual que en el registro real
    return Usuario.objects.create_user(
        usuario=usuario,
        correo=correo or f"{usuario}@example.com",
        password=CONTRASENA,
    )


def crear_viaje(usuario, **extra):
    """
    Esta función sirve para crear un viaje de prueba del usuario indicado.
    Cualquier campo se puede sobrescribir enviándolo como argumento (por ejemplo estado=...).
    """
    # Valores por defecto: un viaje de 11 días con un millón de presupuesto
    datos = {
        "nombre": "Viaje a Cartagena",
        "fecha_inicio": date(2026, 12, 10),
        "fecha_fin": date(2026, 12, 20),
        "presupuesto": Decimal("1000000.00"),
    }
    # Los valores recibidos reemplazan a los de por defecto
    datos.update(extra)
    # Se inserta el viaje en la base de datos
    return Viaje.objects.create(usuario=usuario, **datos)
