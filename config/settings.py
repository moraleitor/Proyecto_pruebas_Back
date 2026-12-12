"""
Configuración de Django para TravelMate.

Aquí se define qué apps están instaladas, cómo se conecta el proyecto a la base
de datos y cómo funciona la autenticación JWT. Los valores sensibles (clave
secreta, contraseña de la base de datos) se leen de variables de entorno para
que no queden escritos en el repositorio.
"""

import os  # permite leer variables de entorno
import sys  # permite saber con qué comando se arrancó (por ejemplo "test")
from datetime import timedelta  # se usa para definir la duración de los tokens
from pathlib import Path  # manejo de rutas de archivos

# Carpeta raíz del proyecto (la que contiene manage.py)
BASE_DIR = Path(__file__).resolve().parent.parent


def _cargar_env():
    """
    Esta función sirve para leer el archivo .env (si existe) y dejar sus valores
    como variables de entorno, sin necesitar ninguna librería extra.
    """
    ruta = BASE_DIR / ".env"
    if not ruta.exists():
        return
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        # Se ignoran líneas vacías, comentarios y líneas sin "="
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, valor = linea.split("=", 1)
        # Las variables que ya vienen del sistema tienen prioridad
        os.environ.setdefault(clave.strip(), valor.strip().strip('"').strip("'"))


_cargar_env()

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
    # App general de TravelMate: reúne los modelos y las capas de todos los módulos
    "apps.apps.TravelmateConfig",
]

# Modelo de usuario propio: así el login JWT usa la tabla Usuario del proyecto
AUTH_USER_MODEL = "travelmate.Usuario"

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

# Por defecto se permiten los puertos habituales de React (Vite y Create React App),
# tanto con localhost como con 127.0.0.1
CORS_ALLOWED_ORIGINS = [
    origen
    for origen in os.environ.get(
        "CORS_ALLOWED_ORIGINS",
        "http://localhost:5173,http://localhost:3000,"
        "http://127.0.0.1:5173,http://127.0.0.1:3000",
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

# Base principal ("default"): si existe DB_NAME se usa PostgreSQL con las credenciales
# del entorno; si no, se usa SQLite para poder desarrollar y probar sin instalar nada.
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

# Segunda base ("supabase"): PostgreSQL en la nube. Solo se activa si se define
# SUPABASE_DB_HOST. Se usa con: manage.py migrate --database=supabase
if os.environ.get("SUPABASE_DB_HOST"):
    _host_supabase = os.environ["SUPABASE_DB_HOST"]
    _usuario_supabase = os.environ.get("SUPABASE_DB_USER", "postgres")
    # Referencia del proyecto en Supabase (es la parte de la URL del proyecto)
    _ref_supabase = os.environ.get("SUPABASE_PROJECT_REF", "aznphsqnccgjuujdzitd")
    # El "pooler" de Supabase (funciona en redes sin IPv6) pide que el usuario
    # sea postgres.<ref>; si se dejó solo "postgres", se completa automáticamente.
    if "pooler.supabase.com" in _host_supabase and "." not in _usuario_supabase:
        _usuario_supabase = f"{_usuario_supabase}.{_ref_supabase}"
    DATABASES["supabase"] = {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("SUPABASE_DB_NAME", "postgres"),
        "USER": _usuario_supabase,
        "PASSWORD": os.environ.get("SUPABASE_DB_PASSWORD", ""),
        "HOST": _host_supabase,
        "PORT": os.environ.get("SUPABASE_DB_PORT", "5432"),
        # Supabase exige conexión cifrada; si no conecta en 10 s, avisa con error
        "OPTIONS": {"sslmode": "require", "connect_timeout": 10},
    }

# Si se define USAR_SUPABASE=True, la API completa usa la base de Supabase
# como base principal (así el backend queda "live" sobre la nube).
# Los tests nunca usan Supabase: así no se crean ni se borran datos en la nube.
if (
    os.environ.get("USAR_SUPABASE") == "True"
    and "supabase" in DATABASES
    and "test" not in sys.argv
):
    DATABASES["default"] = DATABASES["supabase"]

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
