"""
Configuración de Django para TravelMate.

Aquí se define qué apps están instaladas, cómo se conecta el proyecto a la base
de datos y cómo funciona la autenticación JWT. Los valores sensibles (clave
secreta, contraseña de la base de datos) se leen de variables de entorno para
que no queden escritos en el repositorio.
"""

import os  # permite leer variables de entorno
from datetime import timedelta  # se usa para definir la duración de los tokens
from pathlib import Path  # manejo de rutas de archivos

# Carpeta raíz del proyecto (la que contiene manage.py)
BASE_DIR = Path(__file__).resolve().parent.parent

# Clave secreta de Django: en producción se define con la variable DJANGO_SECRET_KEY
SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "django-insecure-clave-solo-para-desarrollo-local",
)

# Modo depuración: se desactiva en producción con DJANGO_DEBUG=False
DEBUG = os.environ.get("DJANGO_DEBUG", "True") == "True"

# Dominios desde los que se permite servir la aplicación (separados por coma)
ALLOWED_HOSTS = [h for h in os.environ.get("DJANGO_ALLOWED_HOSTS", "").split(",") if h]

# ---------------------------------------------------------------------------
# Aplicaciones instaladas
# ---------------------------------------------------------------------------

INSTALLED_APPS = [
    # Apps incluidas en Django
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Librerías de terceros: API REST, JWT y CORS para el frontend en React
    "rest_framework",
    "rest_framework_simplejwt",
    "corsheaders",
    # Apps de TravelMate (una por módulo)
    "apps.usuarios",
    "apps.viajes",
    "apps.destinos",
    "apps.actividades",
    "apps.gastos",
    "apps.sitios_culturales",
    "apps.notas",
]

# Modelo de usuario propio: así el login JWT usa la tabla Usuario del proyecto
AUTH_USER_MODEL = "usuarios.Usuario"

# ---------------------------------------------------------------------------
# Django REST Framework y JWT
# ---------------------------------------------------------------------------

REST_FRAMEWORK = {
    # Todas las peticiones se autentican con el token JWT del encabezado Authorization
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
}

SIMPLE_JWT = {
    # El token de acceso dura 60 minutos
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=60),
    # El token de refresco dura 1 día
    "REFRESH_TOKEN_LIFETIME": timedelta(days=1),
    # La clave primaria de Usuario se llama id_usuario (no "id"), así que se indica aquí
    "USER_ID_FIELD": "id_usuario",
}

# ---------------------------------------------------------------------------
# CORS: orígenes del frontend que pueden consultar la API
# ---------------------------------------------------------------------------

# Por defecto se permiten los puertos habituales de React (Vite y Create React App)
CORS_ALLOWED_ORIGINS = [
    origen
    for origen in os.environ.get(
        "CORS_ALLOWED_ORIGINS", "http://localhost:5173,http://localhost:3000"
    ).split(",")
    if origen
]

# ---------------------------------------------------------------------------
# Middleware (se ejecuta en cada petición, en este orden)
# ---------------------------------------------------------------------------

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",  # debe ir antes de CommonMiddleware
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# Archivo con las rutas principales del proyecto
ROOT_URLCONF = "config.urls"

# Plantillas (solo las usa el panel de administración)
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# Punto de entrada para servidores WSGI
WSGI_APPLICATION = "config.wsgi.application"

# ---------------------------------------------------------------------------
# Base de datos
# ---------------------------------------------------------------------------

# Si existe la variable DB_NAME se usa PostgreSQL con las credenciales del entorno;
# si no, se usa SQLite para poder desarrollar y probar sin instalar nada más.
if os.environ.get("DB_NAME"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ["DB_NAME"],
            "USER": os.environ.get("DB_USER", "postgres"),
            "PASSWORD": os.environ.get("DB_PASSWORD", ""),
            "HOST": os.environ.get("DB_HOST", "localhost"),
            "PORT": os.environ.get("DB_PORT", "5432"),
            "OPTIONS": {
                # Esquema de PostgreSQL donde se crean las tablas
                "options": f"-c search_path={os.environ.get('DB_SCHEMA', 'public')}"
            },
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

# ---------------------------------------------------------------------------
# Validación de contraseñas (la usa el panel de administración)
# ---------------------------------------------------------------------------

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# ---------------------------------------------------------------------------
# Idioma y zona horaria
# ---------------------------------------------------------------------------

LANGUAGE_CODE = "es-co"
TIME_ZONE = "America/Bogota"
USE_I18N = True
USE_TZ = True

# ---------------------------------------------------------------------------
# Archivos estáticos y claves primarias
# ---------------------------------------------------------------------------

# Ruta pública de los archivos estáticos del panel de administración
STATIC_URL = "static/"

# Tipo de clave primaria que se usa por defecto
DEFAULT_AUTO_FIELD = "django.db.models.AutoField"
