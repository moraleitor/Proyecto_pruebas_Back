"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
"""
from django.contrib import admin
from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from apps.usuarios.api.usuarios_api import UsuarioApi
from apps.destinos.api.destinos_api import DestinoApi
from apps.sitios_culturales.api.sitios_culturales_api import SitioCulturalApi
from apps.viajes.api.viajes_api import ViajeApi
from apps.actividades.api.actividades_api import ActividadApi
from apps.gastos.api.gastos_api import GastoApi
from apps.notas.api.notas_api import NotaApi

urlpatterns = [
    # JWT
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # Admin
    path('admin/', admin.site.urls),

    # usuarios: lista y creación
    path('usuarios/', UsuarioApi.as_view(), name="usuarios-all-create"),
    # usuarios: detalle, actualizar y desactivar -> id
    path('usuarios/<int:id>/', UsuarioApi.as_view(), name="usuarios-details"),

    # destinos: lista y creación
    path('destinos/', DestinoApi.as_view(), name="destinos-all-create"),
    # destinos: detalle, actualizar y desactivar -> id
    path('destinos/<int:id>/', DestinoApi.as_view(), name="destinos-details"),

    # sitios_culturales: lista y creación
    path('sitios_culturales/', SitioCulturalApi.as_view(), name="sitios_culturales-all-create"),
    # sitios_culturales: detalle, actualizar y desactivar -> id
    path('sitios_culturales/<int:id>/', SitioCulturalApi.as_view(), name="sitios_culturales-details"),

    # viajes: lista y creación
    path('viajes/', ViajeApi.as_view(), name="viajes-all-create"),
    # viajes: detalle, actualizar y desactivar -> id
    path('viajes/<int:id>/', ViajeApi.as_view(), name="viajes-details"),

    # actividades: lista y creación
    path('actividades/', ActividadApi.as_view(), name="actividades-all-create"),
    # actividades: detalle, actualizar y desactivar -> id
    path('actividades/<int:id>/', ActividadApi.as_view(), name="actividades-details"),

    # gastos: lista y creación
    path('gastos/', GastoApi.as_view(), name="gastos-all-create"),
    # gastos: detalle, actualizar y desactivar -> id
    path('gastos/<int:id>/', GastoApi.as_view(), name="gastos-details"),

    # notas: lista y creación
    path('notas/', NotaApi.as_view(), name="notas-all-create"),
    # notas: detalle, actualizar y desactivar -> id
    path('notas/<int:id>/', NotaApi.as_view(), name="notas-details"),
]
