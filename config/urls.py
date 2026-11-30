"""
Rutas principales de TravelMate.

Cada línea conecta una dirección (URL) con la clase de la capa api que la atiende.
"""

from django.contrib import admin
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from apps.api.actividades_api.actividades_api import ActividadesApi
from apps.api.destinos_api.destinos_api import DestinosApi
from apps.api.gastos_api.gastos_api import GastoDecisionApi, GastosApi, ResumenPresupuestoApi
from apps.api.notas_api.notas_api import NotasApi
from apps.api.sitios_culturales_api.sitios_culturales_api import SitiosCulturalesApi
from apps.api.usuarios_api.usuarios_api import LoginApi, PerfilApi, RegistroApi
from apps.api.viajes_api.viajes_api import ViajesApi

urlpatterns = [
    # Panel de administración de Django
    path("admin/", admin.site.urls),

    # --- Autenticación y usuarios ---
    # Registro público de una cuenta nueva
    path("usuarios/registro/", RegistroApi.as_view(), name="usuarios-registro"),
    # Inicio de sesión: devuelve los tokens JWT
    path("usuarios/login/", LoginApi.as_view(), name="usuarios-login"),
    # Renovación del token de acceso con el token de refresco
    path("usuarios/token/refresh/", TokenRefreshView.as_view(), name="usuarios-token-refresh"),
    # Consulta, edición y baja lógica del perfil de la persona autenticada
    path("usuarios/perfil/", PerfilApi.as_view(), name="usuarios-perfil"),

    # --- Viajes ---
    # Lista y creación de viajes
    path("viajes/", ViajesApi.as_view(), name="viajes-all-create"),
    # Detalle, actualización y desactivación de un viaje
    path("viajes/<int:id>/", ViajesApi.as_view(), name="viajes-details"),

    # --- Destinos ---
    path("destinos/", DestinosApi.as_view(), name="destinos-all-create"),
    path("destinos/<int:id>/", DestinosApi.as_view(), name="destinos-details"),

    # --- Actividades ---
    path("actividades/", ActividadesApi.as_view(), name="actividades-all-create"),
    path("actividades/<int:id>/", ActividadesApi.as_view(), name="actividades-details"),

    # --- Gastos ---
    path("gastos/", GastosApi.as_view(), name="gastos-all-create"),
    path("gastos/<int:id>/", GastosApi.as_view(), name="gastos-details"),
    # El dueño del viaje aprueba o rechaza un gasto pendiente
    path("gastos/<int:id>/decision/", GastoDecisionApi.as_view(), name="gastos-decision"),
    # Resumen del presupuesto de un viaje (total, porcentaje, alerta, categorías)
    path("gastos/resumen/<int:id_viaje>/", ResumenPresupuestoApi.as_view(), name="gastos-resumen"),

    # --- Sitios culturales ---
    path("sitios_culturales/", SitiosCulturalesApi.as_view(), name="sitios-all-create"),
    path("sitios_culturales/<int:id>/", SitiosCulturalesApi.as_view(), name="sitios-details"),

    # --- Notas y pendientes ---
    path("notas/", NotasApi.as_view(), name="notas-all-create"),
    path("notas/<int:id>/", NotasApi.as_view(), name="notas-details"),
]
