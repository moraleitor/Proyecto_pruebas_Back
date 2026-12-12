# TravelMate - Backend

API REST de TravelMate hecha con Django REST Framework, PostgreSQL y autenticación JWT.
Permite organizar viajes, destinos, actividades, gastos (con control de presupuesto),
sitios culturales y notas o pendientes. Cada usuario solo ve y modifica su propia información.

## Estructura

```
config/                Configuración de Django y rutas principales
common/                Clases base (api, servicio, repositorio) y validadores con regex
apps/                  App general de TravelMate
    api/<modulo>_api/              Vista HTTP del módulo y su serializer (valida el formato de los datos)
    service/<modulo>_service/      Reglas de negocio del módulo
    repository/<modulo>_repository/  Consultas a la base de datos del módulo
    models/                        Un archivo por tabla
    admin/                         Un archivo por módulo para el panel /admin/
    migrations/                    Migraciones de la base de datos
tests/
    unit/          Pruebas unitarias (12)
    integration/   Pruebas de integración por HTTP (5)
```

Los módulos son: usuarios, viajes, destinos, actividades, gastos, sitios_culturales y notas.
Por ejemplo, el módulo de notas tiene `api/notas_api/`, `service/notas_service/` y `repository/notas_repository/`.

Flujo de una petición: `api -> serializer -> service -> repository -> modelo`.

## Puesta en marcha

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Bases de datos

El proyecto puede trabajar con tres bases, según las variables de entorno (se pueden poner en un archivo `.env`; hay un ejemplo en `.env.example`):

1. **SQLite** (por defecto): no necesita nada, sirve para desarrollar y probar.
2. **PostgreSQL local**: define `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` y `DB_PORT`. Con Docker: `docker compose up -d` levanta una base lista con esos datos (`travelmate` / `postgres` / `postgres`).
3. **Supabase** (PostgreSQL en la nube): define `SUPABASE_DB_HOST`, `SUPABASE_DB_USER` y `SUPABASE_DB_PASSWORD`. La contraseña se crea en Supabase > Project Settings > Database. Si tu red no tiene IPv6 y aparece el error `failed to resolve host`, usa como host el del *Session pooler* (botón **Connect** de Supabase, algo como `aws-2-us-east-1.pooler.supabase.com`); el usuario se completa solo como `postgres.<ref>`. Para crear las tablas allí: `python manage.py migrate --database=supabase`; para probar la conexión de verdad: `python manage.py showmigrations --database=supabase`. Si además defines `USAR_SUPABASE=True`, toda la API trabaja sobre Supabase y los datos quedan en vivo en la nube. Los tests (`python manage.py test`) nunca usan Supabase, aunque esa variable esté activa.

Otras variables opcionales: `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS` (por defecto acepta `localhost` y `127.0.0.1` en los puertos 5173 y 3000).

## Pruebas

```bash
python manage.py test
```

## Endpoints

Todas las rutas, salvo el registro y el login, exigen el encabezado `Authorization: Bearer <token>`.

| Módulo | Ruta | Métodos |
|---|---|---|
| Registro | `/usuarios/registro/` | POST |
| Login | `/usuarios/login/` | POST |
| Renovar token | `/usuarios/token/refresh/` | POST |
| Perfil | `/usuarios/perfil/` | GET, PUT, PATCH, DELETE |
| Viajes | `/viajes/` y `/viajes/<id>/` | GET, POST / GET, PUT, PATCH, DELETE |
| Destinos | `/destinos/` y `/destinos/<id>/` | igual que viajes (filtro `?viaje=`) |
| Actividades | `/actividades/` y `/actividades/<id>/` | igual que viajes (filtro `?viaje=`) |
| Gastos | `/gastos/` y `/gastos/<id>/` | igual que viajes (filtro `?viaje=`) |
| Decisión de gasto | `/gastos/<id>/decision/` | POST `{"decision": "aprobado" \| "rechazado"}` |
| Resumen de presupuesto | `/gastos/resumen/<id_viaje>/` | GET |
| Sitios culturales | `/sitios_culturales/` y `/sitios_culturales/<id>/` | igual que viajes (filtro `?destino=`) |
| Notas | `/notas/` y `/notas/<id>/` | igual que viajes (filtro `?viaje=`) |

`DELETE` es siempre un borrado lógico: el registro queda con `activo = false` y deja de aparecer.

## Reglas de negocio principales

- Las contraseñas se guardan con hash; usuario, correo, celular y textos se validan con expresiones regulares.
- La fecha final de un viaje no puede ser anterior a la inicial. El estado avanza de planeado a en curso y luego a finalizado (se puede cancelar mientras no esté finalizado).
- Las actividades deben quedar dentro de las fechas del viaje, y no se crean actividades ni gastos en viajes finalizados o cancelados.
- Un gasto que haga superar el presupuesto queda pendiente hasta que el dueño del viaje lo apruebe o lo rechace. Solo los gastos aprobados cuentan en el total ejecutado.
- El resumen del presupuesto avisa cuando se llega al 80 % y calcula el total por categoría y el gasto promedio diario (total aprobado dividido entre los días del viaje).
