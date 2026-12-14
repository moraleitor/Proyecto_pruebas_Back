# G07.02 - Validacion funcional de viajes

## 1. Informacion general

- Proyecto: TravelMate.
- Responsable de la verificacion: Gabriela.
- Autor de las pruebas originales: Felipe Morales Ortiz.
- Fecha: 13 y 14 de diciembre de 2026.
- Herramienta: Selenium WebDriver 4.55.0.
- Node.js: 24.24.0.
- Frontend: React y Vite.
- Backend: Django REST Framework.
- Base de datos: SQLite local.
- Commit del frontend: 0251157.

## 2. Objetivo

Verificar el funcionamiento del modulo de viajes
desde la interfaz de usuario hasta la API REST
y la persistencia en la base de datos local.

## 3. Resultados individuales

| Caso | Descripcion | Resultado |
|---|---|---|
| PF-G09 | Creacion de viajes | Aprobada |
| PF-G10 | Rechazo de fechas invertidas | Aprobada |
| PF-G11 | Buscador de viajes | Aprobada |
| PF-G12 | Edicion de viajes | Aprobada |
| PF-G13 | Borrado logico de viajes | Aprobada |
| PF-G14 | Privacidad entre usuarios | Aprobada |

## 4. Verificaciones complementarias

### PF-G09 - Creacion

Se confirmo la creacion del viaje mediante HTTP 201.

El registro ID 1 fue almacenado con el nombre
Viaje a Cartagena, presupuesto de 1500000,
estado planeado y activo=True.

### PF-G10 - Fechas invertidas

La interfaz rechazo una fecha final anterior
a la fecha inicial.

La consulta independiente de SQLite confirmo
que el viaje invalido no fue almacenado.

### PF-G11 - Busqueda

Se ejecutaron conjuntamente F-09 y F-11
para garantizar la existencia de los dos
viajes del escenario de prueba.

Los registros 2 y 3 permanecieron activos
y asociados al mismo propietario.

El filtro no elimino informacion almacenada.

### PF-G12 - Edicion

El viaje ID 4 fue actualizado con el nombre
Viaje ya editado.

No se encontro otro registro con el nombre
anterior para el mismo propietario.

### PF-G13 - Borrado logico

El viaje ID 5 fue eliminado desde la interfaz.

La API respondio HTTP 204 al DELETE y HTTP 404
a la consulta posterior por identificador.

SQLite confirmo que el registro permanece
almacenado con activo=False.

### PF-G14 - Privacidad

El viaje ID 6 pertenece a otro usuario.

La consulta realizada por el usuario ajeno
devolvio HTTP 404.

SQLite confirmo que el viaje existe,
permanece activo y conserva su propietario.

## 5. Regresion del modulo

- Pruebas ejecutadas: 6.
- Pruebas aprobadas: 6.
- Pruebas fallidas: 0.
- Pruebas canceladas: 0.
- Pruebas omitidas: 0.
- Duracion: 8877.7084 ms.
- Codigo de salida: 0.

## 6. Regresion acumulada

- Modulos: autenticacion y viajes.
- Pruebas ejecutadas: 14.
- Pruebas aprobadas: 14.
- Pruebas fallidas: 0.
- Pruebas canceladas: 0.
- Duracion: 23393.8074 ms.
- Codigo de salida: 0.

## 7. Observaciones tecnicas

Se registraron mensajes del navegador Chrome,
conexiones Broken pipe y advertencias de
conversion de finales de linea.

Estas observaciones no impidieron la
aprobacion de las pruebas ejecutadas.

Se detecto tambien una incidencia de
codificacion en la evidencia del buscador.

Las observaciones se documentaron en el
archivo 38_incidencias_entorno_G07.txt.

## 8. Limitaciones

La prueba F-11 depende parcialmente de F-09
para preparar el escenario de busqueda.

La prueba F-14 comprueba la privacidad de
lectura, pero no verifica de forma independiente
todas las operaciones de escritura sobre
recursos ajenos.

Las verificaciones fueron realizadas con
SQLite local, no con PostgreSQL o Supabase.

Los seis casos originales no comprueban
especificamente la correccion DEF-G06-01
desde la interfaz grafica.

## 9. Conclusion

Las seis pruebas funcionales del modulo
de viajes fueron aprobadas.

La regresion acumulada de autenticacion
y viajes finalizo con 14 pruebas aprobadas
y cero fallos.

Se verifico la comunicacion entre la
interfaz, la API REST y la base de datos
local, junto con las principales reglas
funcionales contempladas por estos casos.

No se identificaron nuevos defectos
funcionales confirmados durante este bloque.


## 10. Referencia del repositorio

Commit del backend al cierre documental: 4687476

