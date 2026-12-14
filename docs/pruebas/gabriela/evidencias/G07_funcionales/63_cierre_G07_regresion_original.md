# G07.03 - Cierre de la regresion funcional original

## 1. Informacion general

- Proyecto: TravelMate.
- Responsable de la verificacion: Gabriela.
- Autor de las pruebas originales: Felipe Morales Ortiz.
- Fecha: 14 de diciembre de 2026.
- Herramienta: Selenium WebDriver 4.55.0.
- Node.js: 24.24.0.
- NPM: 11.21.3.
- Frontend: React y Vite.
- Backend: Django REST Framework.
- Base de datos: SQLite local.
- Commit frontend: 0251157.
- Commit backend al cierre documental: 7d26e6d.

## 2. Objetivo

Comprobar que las modificaciones realizadas en
los modulos de usuarios, viajes y actividades
no introduzcan regresiones funcionales en los
casos contemplados por el plan original.

## 3. Resultados por modulo

| Modulo | Ejecutadas | Aprobadas | Fallidas |
|---|---:|---:|---:|
| Autenticacion | 8 | 8 | 0 |
| Viajes | 6 | 6 | 0 |
| Actividades | 1 | 1 | 0 |
| Destinos | 3 | 3 | 0 |
| Gastos | 2 | 2 | 0 |
| Sitios culturales | 1 | 1 | 0 |
| Notas | 1 | 1 | 0 |
| Total | 22 | 22 | 0 |

## 4. Regresion de modulos relacionados

- Pruebas ejecutadas: 8.
- Pruebas aprobadas: 8.
- Pruebas fallidas: 0.
- Pruebas canceladas: 0.
- Pruebas omitidas: 0.
- Duracion: 10788.2261 ms.
- Codigo de salida: 0.

## 5. Regresion funcional completa

- Pruebas ejecutadas: 22.
- Suites ejecutadas: 3.
- Pruebas aprobadas: 22.
- Pruebas fallidas: 0.
- Pruebas canceladas: 0.
- Pruebas omitidas: 0.
- Duracion: 35655.3318 ms.
- Codigo de salida: 0.
- Porcentaje de aprobacion: 100%.

## 6. Relacion con las pruebas del backend

La ultima regresion de G06 finalizo con
67 pruebas aprobadas y cero fallos.

La regresion funcional de G07.03 finalizo
con 22 pruebas aprobadas y cero fallos.

Son dos ejecuciones independientes que
verifican diferentes niveles del sistema.

## 7. Observaciones

Se observaron mensajes Broken pipe en Django
y mensajes informativos del navegador Chrome.

Estas observaciones no impidieron la aprobacion
de las pruebas ejecutadas.

El registro detallado se conserva en el archivo
38_incidencias_entorno_G07.txt.

## 8. Evidencias

- 60_PF_G17_creacion_actividad.txt
- 60A_PF_G17_persistencia_actividad.txt
- 61_regresion_G07_modulos_relacionados.txt
- 62_regresion_G07_funcional_completa.txt

## 9. Limitaciones

Las verificaciones fueron realizadas con
SQLite local y no con Supabase.

Los resultados corresponden a los escenarios
contemplados por el plan original.

No representan una cobertura total del codigo.

Algunos casos originales dependen de datos
generados por pruebas anteriores.

El plan original no comprueba especificamente
desde la interfaz todas las reglas de actividades
ni la correccion DEF-G06-01.

## 10. Conclusion

La regresion funcional original finalizo con
22 pruebas aprobadas y cero fallos.

No se detectaron regresiones funcionales en
los escenarios ejecutados tras las modificaciones
realizadas en el backend.

Se continuara con pruebas complementarias
enfocadas en actividades, privacidad e
integridad de fechas entre viajes y actividades.

