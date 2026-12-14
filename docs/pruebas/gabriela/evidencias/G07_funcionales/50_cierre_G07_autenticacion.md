# G07.01 - Validacion funcional de autenticacion

## Informacion general

- Proyecto: TravelMate.
- Responsable de la verificacion: Gabriela.
- Autor de las pruebas originales: Felipe Morales Ortiz.
- Fecha: 13 de diciembre de 2026.
- Herramienta: Selenium WebDriver 4.55.0.
- Node.js: 24.24.0.
- Frontend: React y Vite.
- Backend: Django REST Framework.
- Base de datos: SQLite local.
- Commit del frontend: 0251157.
- Commit del backend probado: b03a711.

## Resultados individuales

| Caso | Descripcion | Resultado |
|---|---|---|
| PF-G01 | Proteccion de rutas privadas | Aprobada |
| PF-G02 | Registro de usuarios | Aprobada |
| PF-G03 | Registro duplicado | Aprobada |
| PF-G04 | Validacion de campos | Aprobada |
| PF-G05 | Inicio de sesion correcto | Aprobada |
| PF-G06 | Contrasena incorrecta | Aprobada |
| PF-G07 | Campos vacios | Aprobada |
| PF-G08 | Cierre de sesion | Aprobada |

## Regresion conjunta

- Pruebas ejecutadas: 8.
- Pruebas aprobadas: 8.
- Pruebas fallidas: 0.
- Pruebas canceladas: 0.
- Duracion total: 16799.9498 ms.
- Codigo de salida: 0.

## Verificaciones complementarias

- Registro de usuario mediante HTTP 201.
- Persistencia del usuario en SQLite.
- Rechazo de registro duplicado mediante HTTP 400.
- Ausencia de nombres de usuario duplicados.
- Ausencia de los datos invalidos consultados.
- Inicio de sesion mediante HTTP 200.
- Acceso autenticado al modulo de viajes.
- Acceso autenticado al modulo de gastos.
- Proteccion de rutas despues del cierre de sesion.

## Limitaciones

El caso F-04 no valida de forma aislada el correo.
El caso F-08 verifica el cierre de sesion desde la
interfaz, no la revocacion de tokens JWT emitidos.

La revision posterior de los registros de Django
confirmo una respuesta HTTP 401 ante el intento
de inicio de sesion con contrasena incorrecta.

Esta respuesta se observo tanto en la ejecucion
individual como en la regresion de autenticacion.

## Conclusion

Las ocho pruebas funcionales de autenticacion
fueron aprobadas individualmente y en una
regresion conjunta.

Se verifico la comunicacion real entre el frontend,
el backend y la base de datos local.

Durante este bloque no se confirmaron nuevos
defectos funcionales de TravelMate.

Las observaciones tecnicas del navegador y del
entorno no impidieron la aprobacion de los casos.
