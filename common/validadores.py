"""
Validadores con expresiones regulares para las entradas de datos.

Este módulo sirve para tres cosas:
1. Guardar en un solo sitio los patrones (regex) que usan todos los serializers.
2. Dar mensajes de error claros en español cuando un dato no cumple el formato.
3. Poder probar cada patrón por separado en las pruebas unitarias.
"""

from django.core.validators import RegexValidator  # clase de Django que valida un texto contra una regex

# ---------------------------------------------------------------------------
# Patrones (expresiones regulares)
# ---------------------------------------------------------------------------

# Nombre de usuario: de 4 a 30 caracteres entre letras, números y guion bajo
PATRON_USUARIO = r"^[A-Za-z0-9_]{4,30}$"

# Correo: texto, una arroba, un dominio y al menos una extensión (ej. .com)
PATRON_CORREO = r"^[\w.+\-]+@[A-Za-z0-9\-]+(\.[A-Za-z0-9\-]+)+$"

# Contraseña: de 8 a 64 caracteres con al menos una letra y al menos un número
PATRON_CONTRASENA = r"^(?=.*[A-Za-z])(?=.*\d).{8,64}$"

# Celular colombiano: 10 dígitos que empiezan por 3, con prefijo +57 opcional
PATRON_CELULAR = r"^(\+57)?3\d{9}$"

# Nombre de persona: letras (con tildes y ñ), espacios y apóstrofe, de 2 a 100 caracteres
PATRON_NOMBRE_PERSONA = r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ' ]{2,100}$"

# Texto corto (nombres de viaje, destino, actividad, sitio): letras, números y signos comunes
PATRON_TEXTO_CORTO = r"^[\w\s.,:;()'’\-&/#]{2,150}$"

# Categoría de un gasto: solo letras y espacios, de 3 a 50 caracteres
PATRON_CATEGORIA = r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ ]{3,50}$"

# ---------------------------------------------------------------------------
# Validadores listos para usar en los serializers
# ---------------------------------------------------------------------------

# Valida el nombre de usuario con su patrón y devuelve un mensaje fácil de entender
validar_usuario = RegexValidator(
    regex=PATRON_USUARIO,
    message="El usuario debe tener de 4 a 30 caracteres: letras, números o guion bajo.",
)

# Valida el formato del correo electrónico
validar_correo = RegexValidator(
    regex=PATRON_CORREO,
    message="El correo electrónico no tiene un formato válido.",
)

# Valida que la contraseña sea medianamente segura
validar_contrasena = RegexValidator(
    regex=PATRON_CONTRASENA,
    message="La contraseña debe tener de 8 a 64 caracteres, con al menos una letra y un número.",
)

# Valida el número de celular colombiano
validar_celular = RegexValidator(
    regex=PATRON_CELULAR,
    message="El celular debe tener 10 dígitos y empezar por 3 (se admite el prefijo +57).",
)

# Valida el nombre de una persona
validar_nombre_persona = RegexValidator(
    regex=PATRON_NOMBRE_PERSONA,
    message="El nombre solo puede tener letras y espacios (mínimo 2 caracteres).",
)

# Valida los textos cortos como el nombre de un viaje o de un destino
validar_texto_corto = RegexValidator(
    regex=PATRON_TEXTO_CORTO,
    message="El texto debe tener entre 2 y 150 caracteres y no puede incluir símbolos extraños.",
)

# Valida la categoría de un gasto
validar_categoria = RegexValidator(
    regex=PATRON_CATEGORIA,
    message="La categoría solo puede tener letras y espacios (de 3 a 50 caracteres).",
)
